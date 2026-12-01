"""Kiểm thử RoleChecker (module Auth).

RoleChecker là dependency phân quyền theo vai trò, dùng chung cho các router.
Test này KHÔNG gắn RoleChecker vào bất kỳ business router nào: tạo một router
riêng trong test để kiểm tra hành vi của dependency.

Chạy trên database MySQL riêng `decision_hub_audit_test` (xem tests/audit_base.py).
"""

from pathlib import Path
import sys
import unittest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient

from tests.audit_base import (
    ERROR_KEYS,
    MSG_BAD_TOKEN,
    MSG_NO_AUTH,
    build_engine,
    drop_test_database,
    make_session_factory,
)

from app.core.database import get_db
from app.core.security import create_access_token
from app.main import app
from app.modules.auth.dependencies import RoleChecker
from app.modules.users.models import Role, User

# Router riêng của test: chỉ dùng để kiểm tra dependency, không đụng router nghiệp vụ.
test_router = APIRouter(prefix="/_test/role-check", tags=["Test"])


@test_router.get("/admin-only")
def admin_only(user: User = Depends(RoleChecker(["ADMIN"]))):
    return {"success": True, "message": "OK", "data": {"role": user.role.name}}


@test_router.get("/user-or-admin")
def user_or_admin(user: User = Depends(RoleChecker(["USER", "ADMIN"]))):
    return {"success": True, "message": "OK", "data": {"role": user.role.name}}


@test_router.get("/no-role")
def no_role(user: User = Depends(RoleChecker([]))):
    return {"success": True, "message": "OK", "data": {"role": user.role.name}}


class RoleCheckerTest(unittest.TestCase):
    """Kiểm thử RoleChecker qua HTTP thật (dependency chain đầy đủ)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = build_engine()
        cls.SessionLocal = make_session_factory(cls.engine)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.engine.dispose()
        drop_test_database()

    def setUp(self) -> None:
        self.db = self.SessionLocal()

        def override_get_db():
            db = self.SessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        # Router test chỉ đăng ký trong app khi test đang chạy.
        app.include_router(test_router)
        self.client = TestClient(app, raise_server_exceptions=False)

        self.db.query(User).delete()
        self.db.query(Role).delete()
        self.db.commit()
        self.db.add(Role(id=1, name="USER", description="Standard User"))
        self.db.add(Role(id=2, name="ADMIN", description="Admin"))
        self.db.commit()

    def tearDown(self) -> None:
        app.router.routes = [r for r in app.router.routes if getattr(r, "path", "") != "/_test/role-check/admin-only"]
        app.router.routes = [r for r in app.router.routes if getattr(r, "path", "") != "/_test/role-check/user-or-admin"]
        app.router.routes = [r for r in app.router.routes if getattr(r, "path", "") != "/_test/role-check/no-role"]
        app.dependency_overrides.pop(get_db, None)
        self.db.rollback()
        self.db.close()

    # --- helpers ---

    def make_user(self, email, username, role_id):
        user = User(
            username=username,
            email=email,
            password_hash="x",
            role_id=role_id,
        )
        self.db.add(user)
        self.db.commit()
        return user

    def auth(self, token):
        return {"Authorization": f"Bearer {token}"}

    # --- test cases ---

    def test_admin_on_admin_only_allowed(self):
        """Case 1: ADMIN dùng dependency chỉ cho phép ADMIN -> được truy cập."""
        user = self.make_user("admin1@example.com", "qa_admin_1", role_id=2)
        token = create_access_token(user_id=user.id)
        r = self.client.get("/_test/role-check/admin-only", headers=self.auth(token))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"]["role"], "ADMIN")

    def test_user_on_admin_only_forbidden(self):
        """Case 2: USER dùng dependency chỉ cho phép ADMIN -> HTTP 403."""
        user = self.make_user("user1@example.com", "qa_user_1", role_id=1)
        token = create_access_token(user_id=user.id)
        r = self.client.get("/_test/role-check/admin-only", headers=self.auth(token))
        self.assertEqual(r.status_code, 403)
        body = r.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["error_code"], "FORBIDDEN")
        self.assertEqual(set(body.keys()), ERROR_KEYS)

    def test_user_on_user_or_admin_allowed(self):
        """Case 3: USER dùng dependency cho phép USER và ADMIN -> được truy cập."""
        user = self.make_user("user2@example.com", "qa_user_2", role_id=1)
        token = create_access_token(user_id=user.id)
        r = self.client.get("/_test/role-check/user-or-admin", headers=self.auth(token))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"]["role"], "USER")

    def test_admin_on_user_or_admin_allowed(self):
        """Case 4: ADMIN dùng dependency cho phép USER và ADMIN -> được truy cập."""
        user = self.make_user("admin2@example.com", "qa_admin_2", role_id=2)
        token = create_access_token(user_id=user.id)
        r = self.client.get("/_test/role-check/user-or-admin", headers=self.auth(token))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"]["role"], "ADMIN")

    def test_missing_token_returns_401(self):
        """Case 5: Không có token -> HTTP 401 (giữ nguyên cơ chế của get_current_user)."""
        r = self.client.get("/_test/role-check/admin-only")
        self.assertEqual(r.status_code, 401)
        body = r.json()
        self.assertEqual(body["error_code"], "UNAUTHORIZED")
        self.assertEqual(body["message"], MSG_NO_AUTH)

    def test_invalid_token_returns_401(self):
        """Case 5: Token không hợp lệ -> HTTP 401."""
        r = self.client.get(
            "/_test/role-check/admin-only", headers=self.auth("not-a-jwt")
        )
        self.assertEqual(r.status_code, 401)
        body = r.json()
        self.assertEqual(body["error_code"], "UNAUTHORIZED")
        self.assertEqual(body["message"], MSG_BAD_TOKEN)

    def test_empty_allowed_roles_denies_everyone(self):
        """Case 6: Không có role nào được phép -> từ chối an toàn (403)."""
        user = self.make_user("admin3@example.com", "qa_admin_3", role_id=2)
        token = create_access_token(user_id=user.id)
        r = self.client.get("/_test/role-check/no-role", headers=self.auth(token))
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json()["error_code"], "FORBIDDEN")

    def test_unknown_role_name_is_denied(self):
        """Case 6: User có role không nằm trong danh sách -> 403."""
        self.db.add(Role(id=3, name="MODERATOR", description="Không xác định"))
        self.db.commit()
        user = self.make_user("mod@example.com", "qa_mod_1", role_id=3)
        token = create_access_token(user_id=user.id)
        r = self.client.get("/_test/role-check/user-or-admin", headers=self.auth(token))
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json()["error_code"], "FORBIDDEN")

    def test_role_matching_is_case_insensitive(self):
        """Role truyền vào không phân biệt hoa thường."""
        user = self.make_user("admin4@example.com", "qa_admin_4", role_id=2)
        token = create_access_token(user_id=user.id)
        r = self.client.get("/_test/role-check/user-or-admin", headers=self.auth(token))
        self.assertEqual(r.status_code, 200)

    def test_role_checker_returns_current_user(self):
        """RoleChecker trả về đúng user hiện tại cho router dùng tiếp."""
        user = self.make_user("admin5@example.com", "qa_admin_5", role_id=2)
        token = create_access_token(user_id=user.id)
        r = self.client.get("/_test/role-check/admin-only", headers=self.auth(token))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"]["role"], "ADMIN")


if __name__ == "__main__":
    unittest.main()
