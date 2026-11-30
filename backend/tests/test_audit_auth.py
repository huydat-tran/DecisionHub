"""Kiểm thử Audit A+B: Register/Login, Token hết hạn và xác thực.

Chạy trên database MySQL riêng `decision_hub_audit_test` (xem tests/audit_base.py).
Không sửa bất kỳ production code nào.
"""

from datetime import timedelta
from pathlib import Path
import sys
import unittest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from tests.audit_base import (
    ERROR_KEYS,
    MSG_BAD_CREDENTIALS,
    MSG_BAD_TOKEN,
    MSG_NO_AUTH,
    MSG_VALIDATION,
    build_engine,
    drop_test_database,
    make_session_factory,
)

from app.core.database import get_db
from app.core.security import create_access_token
from app.main import app
from app.modules.decision.models import (
    Decision,
    DecisionCriterion,
    DecisionResult,
    HardConstraint,
)
from app.modules.food.models_food import Food, FoodIngredient, Ingredient
from app.modules.users.models import Role, User


class AuditBaseTest(unittest.TestCase):
    """Tiện ích: app FastAPI + MySQL test DB + seed dữ liệu tối thiểu."""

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
        self.client = TestClient(app, raise_server_exceptions=False)

        for model in (
            Decision,
            FoodIngredient,
            Food,
            Ingredient,
            DecisionCriterion,
            HardConstraint,
            User,
            Role,
        ):
            self.db.query(model).delete()
        self.db.commit()

        self.db.add(Role(id=1, name="USER", description="Standard User"))
        self.db.commit()

    def tearDown(self) -> None:
        app.dependency_overrides.pop(get_db, None)
        self.db.rollback()
        self.db.close()

    # --- helpers ---
    def register(self, email, username, password="QaTest@123"):
        return self.client.post(
            "/auth/register",
            json={"email": email, "username": username, "password": password},
        )

    def login(self, email, password="QaTest@123"):
        return self.client.post(
            "/auth/login", json={"email": email, "password": password}
        )

    def auth(self, token):
        return {"Authorization": f"Bearer {token}"}

    def make_user(self, email, username, password_hash="x"):
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            role_id=1,
        )
        self.db.add(user)
        self.db.commit()
        return user


class TestRegisterLogin(AuditBaseTest):
    """A. Kiểm thử đăng ký và đăng nhập."""

    def test_a01_register_valid_returns_201(self):
        r = self.register("a1@example.com", "qa_user_a")
        self.assertEqual(r.status_code, 201)
        body = r.json()
        self.assertTrue(body["success"])
        self.assertEqual(body["message"], "Đăng ký thành công.")
        self.assertEqual(body["data"]["email"], "a1@example.com")
        self.assertEqual(body["data"]["role"], "USER")
        self.assertNotIn("password", body["data"])
        self.assertNotIn("password_hash", body["data"])

    def test_a02_register_duplicate_email_returns_409(self):
        self.register("dup@example.com", "qa_user_1")
        r = self.register("dup@example.com", "qa_user_2")
        self.assertEqual(r.status_code, 409)
        body = r.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["error_code"], "CONFLICT")
        self.assertEqual(body["message"], "Email đã được đăng ký.")
        self.assertEqual(set(body.keys()), ERROR_KEYS)

    def test_a03_register_duplicate_username_returns_409(self):
        self.register("u1@example.com", "qa_user_1")
        r = self.register("u2@example.com", "qa_user_1")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json()["error_code"], "CONFLICT")
        self.assertEqual(r.json()["message"], "Username đã được sử dụng.")

    def test_a04_register_missing_field_returns_422(self):
        r = self.client.post("/auth/register", json={"email": "x@example.com"})
        self.assertEqual(r.status_code, 422)
        body = r.json()
        self.assertEqual(body["error_code"], "VALIDATION_ERROR")
        self.assertEqual(body["message"], MSG_VALIDATION)
        fields = [e["field"] for e in body["errors"]]
        self.assertIn("body.username", fields)
        self.assertIn("body.password", fields)

    def test_a05_register_invalid_email_returns_422(self):
        r = self.register("not-an-email", "qa_user_1")
        self.assertEqual(r.status_code, 422)
        body = r.json()
        self.assertEqual(body["error_code"], "VALIDATION_ERROR")
        self.assertIn("body.email", [e["field"] for e in body["errors"]])

    def test_a06_register_password_without_uppercase_returns_422(self):
        r = self.register("a@example.com", "qa_user_1", "qa_test@123")
        self.assertEqual(r.status_code, 422)
        matched = [e for e in r.json()["errors"] if e["field"] == "body.password"]
        self.assertTrue(matched)
        self.assertIn("hoa", matched[0]["message"])

    def test_a07_register_password_without_special_char_returns_422(self):
        r = self.register("a@example.com", "qa_user_1", "QaTest12345")
        self.assertEqual(r.status_code, 422)
        matched = [e for e in r.json()["errors"] if e["field"] == "body.password"]
        self.assertTrue(matched)
        self.assertIn("đặc biệt", matched[0]["message"])

    def test_a08_register_password_too_short_returns_422(self):
        r = self.register("a@example.com", "qa_user_1", "Ab@123")
        self.assertEqual(r.status_code, 422)
        self.assertIn("body.password", [e["field"] for e in r.json()["errors"]])

    def test_a09_register_username_too_short_returns_422(self):
        r = self.register("a@example.com", "ab")
        self.assertEqual(r.status_code, 422)
        self.assertIn("body.username", [e["field"] for e in r.json()["errors"]])

    def test_a10_register_password_over_72_bytes_returns_422(self):
        long_pw = "A@" + "a" * 71  # 73 byte
        r = self.register("a@example.com", "qa_user_1", long_pw)
        self.assertEqual(r.status_code, 422)
        matched = [e for e in r.json()["errors"] if e["field"] == "body.password"]
        self.assertTrue(matched)
        self.assertIn("72 byte", matched[0]["message"])

    def test_a11_login_correct_returns_token(self):
        self.register("login@example.com", "qa_user_1")
        r = self.login("login@example.com")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertTrue(body["success"])
        self.assertEqual(body["message"], "Đăng nhập thành công.")
        self.assertEqual(body["data"]["token_type"], "bearer")
        token = body["data"]["access_token"]
        self.assertTrue(token)
        self.assertEqual(len(token.split(".")), 3)
        self.assertEqual(body["data"]["user"]["email"], "login@example.com")
        self.assertNotIn("password_hash", body["data"]["user"])

    def test_a12_login_wrong_password_returns_401(self):
        self.register("wrong@example.com", "qa_user_1")
        r = self.login("wrong@example.com", password="WrongPass@999")
        self.assertEqual(r.status_code, 401)
        body = r.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["error_code"], "UNAUTHORIZED")
        self.assertEqual(body["message"], MSG_BAD_CREDENTIALS)

    def test_a13_login_nonexistent_account_returns_401(self):
        r = self.login("nobody@example.com")
        self.assertEqual(r.status_code, 401)
        body = r.json()
        self.assertEqual(body["error_code"], "UNAUTHORIZED")
        self.assertEqual(body["message"], MSG_BAD_CREDENTIALS)

    def test_a14_login_invalid_email_format_returns_422(self):
        r = self.login("khong-phai-email")
        self.assertEqual(r.status_code, 422)
        body = r.json()
        self.assertEqual(body["error_code"], "VALIDATION_ERROR")
        self.assertIn("body.email", [e["field"] for e in body["errors"]])

    def test_a15_login_missing_password_returns_422(self):
        r = self.client.post("/auth/login", json={"email": "a@example.com"})
        self.assertEqual(r.status_code, 422)
        self.assertIn("body.password", [e["field"] for e in r.json()["errors"]])

    def test_a16_registered_password_is_hashed_not_plaintext(self):
        self.register("hash@example.com", "qa_user_1", "QaTest@123")
        user = self.db.query(User).filter(User.email == "hash@example.com").one()
        self.assertNotEqual(user.password_hash, "QaTest@123")
        self.assertTrue(user.password_hash.startswith("$2"))

    def test_a17_login_message_does_not_leak_email_existence(self):
        """Thông báo lỗi đăng nhập phải giống nhau dù email có tồn tại hay không."""
        self.register("exists@example.com", "qa_user_1")
        r1 = self.login("exists@example.com", password="WrongPass@999")
        r2 = self.login("notexists@example.com", password="WrongPass@999")
        self.assertEqual(r1.status_code, 401)
        self.assertEqual(r2.status_code, 401)
        self.assertEqual(r1.json()["message"], r2.json()["message"])


class TestTokenAndAuthentication(AuditBaseTest):
    """B. Kiểm thử token hết hạn và xác thực."""

    def test_b01_access_protected_api_without_token_returns_401(self):
        r = self.client.get("/users/me")
        self.assertEqual(r.status_code, 401)
        body = r.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["error_code"], "UNAUTHORIZED")
        self.assertEqual(body["message"], MSG_NO_AUTH)
        self.assertEqual(set(body.keys()), ERROR_KEYS)

    def test_b02_access_with_invalid_token_returns_401(self):
        r = self.client.get(
            "/users/me", headers=self.auth("eyJhbGciOiJIUzI1NiJ9.bad.sig")
        )
        self.assertEqual(r.status_code, 401)
        body = r.json()
        self.assertEqual(body["error_code"], "UNAUTHORIZED")
        self.assertEqual(body["message"], MSG_BAD_TOKEN)

    def test_b03_access_with_garbage_token_returns_401(self):
        r = self.client.get("/users/me", headers=self.auth("not-a-jwt"))
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_b04_access_with_expired_token_returns_401(self):
        user = self.make_user("expired@example.com", "qa_user_a")
        expired = create_access_token(
            user_id=user.id, expires_delta=timedelta(minutes=-10)
        )
        r = self.client.get("/users/me", headers=self.auth(expired))
        self.assertEqual(r.status_code, 401)
        body = r.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["error_code"], "UNAUTHORIZED")
        self.assertEqual(body["message"], MSG_BAD_TOKEN)

    def test_b05_access_with_valid_token_returns_200(self):
        user = self.make_user("valid@example.com", "qa_user_a")
        token = create_access_token(user_id=user.id)
        r = self.client.get("/users/me", headers=self.auth(token))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertTrue(body["success"])
        self.assertEqual(body["data"]["email"], "valid@example.com")
        self.assertNotIn("password_hash", body["data"])

    def test_b06_token_signed_with_other_secret_returns_401(self):
        import jwt

        other = jwt.encode(
            {"sub": "1", "type": "access", "exp": 9999999999},
            "another-secret-key-that-is-wrong",
            algorithm="HS256",
        )
        r = self.client.get("/users/me", headers=self.auth(other))
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_b07_token_without_access_type_returns_401(self):
        import jwt

        from app.core.config import settings

        wrong_type = jwt.encode(
            {"sub": "1", "type": "refresh", "exp": 9999999999},
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM,
        )
        r = self.client.get("/users/me", headers=self.auth(wrong_type))
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_b08_token_of_deleted_user_returns_401(self):
        user = self.make_user("deleted@example.com", "qa_user_a")
        token = create_access_token(user_id=user.id)
        self.db.delete(user)
        self.db.commit()
        r = self.client.get("/users/me", headers=self.auth(token))
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_b09_history_without_token_returns_401(self):
        r = self.client.get("/decisions/history")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_b10_history_with_expired_token_returns_401(self):
        user = self.make_user("expired@example.com", "qa_user_a")
        expired = create_access_token(
            user_id=user.id, expires_delta=timedelta(minutes=-1)
        )
        r = self.client.get("/decisions/history", headers=self.auth(expired))
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_b11_non_bearer_scheme_returns_401(self):
        r = self.client.get("/users/me", headers={"Authorization": "Basic abc123"})
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_b12_patch_profile_without_token_returns_401(self):
        r = self.client.patch("/users/me", json={"username": "new_name_here"})
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_b13_expired_token_is_rejected_not_silently_accepted(self):
        """Token hết hạn phải bị từ chối, không được coi như hợp lệ."""
        user = self.make_user("exp2@example.com", "qa_user_a")
        expired = create_access_token(
            user_id=user.id, expires_delta=timedelta(seconds=-1)
        )
        r = self.client.get("/users/me", headers=self.auth(expired))
        self.assertEqual(r.status_code, 401)
        self.assertFalse(r.json()["success"])


if __name__ == "__main__":
    unittest.main()
