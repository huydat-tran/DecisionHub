"""Kiểm thử Audit C: Quyền truy cập dữ liệu người dùng (IDOR / cross-user).

Chạy trên database MySQL riêng `decision_hub_audit_test` (xem tests/audit_base.py).
Không sửa bất kỳ production code nào.
"""

from decimal import Decimal
from pathlib import Path
import sys
import unittest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from tests.audit_base import (
    ERROR_KEYS,
    MSG_NO_AUTH,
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


class AuditAuthzBaseTest(unittest.TestCase):
    """Seed 2 user độc lập (A, B) + món ăn + tiêu chí + hard constraints."""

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

        self.user_a = self.make_user("usera@example.com", "qa_user_a")
        self.user_b = self.make_user("userb@example.com", "qa_user_b")
        self.token_a = create_access_token(user_id=self.user_a.id)
        self.token_b = create_access_token(user_id=self.user_b.id)

        self.db.add_all(
            [
                DecisionCriterion(
                    id=1,
                    domain="food",
                    name="Giá",
                    direction="min",
                    weight=Decimal("0.4000"),
                ),
                DecisionCriterion(
                    id=2,
                    domain="food",
                    name="Mức phù hợp nhu cầu/khẩu vị",
                    direction="max",
                    weight=Decimal("0.3500"),
                ),
                DecisionCriterion(
                    id=3,
                    domain="food",
                    name="Thời gian chuẩn bị",
                    direction="min",
                    weight=Decimal("0.2500"),
                ),
            ]
        )
        self.db.add_all(
            [
                HardConstraint(
                    id=1,
                    domain="food",
                    name="Ngân sách tối đa",
                    field_name="price",
                    operator="<=",
                    is_active=True,
                ),
                HardConstraint(
                    id=2,
                    domain="food",
                    name="Loại bữa ăn",
                    field_name="meal_type",
                    operator="=",
                    is_active=True,
                ),
            ]
        )
        ing = Ingredient(id=1, name="Thịt bò")
        self.db.add(ing)
        food = Food(
            id=1,
            name="Phở bò tái",
            price=Decimal("45000.00"),
            meal_type="breakfast",
            prep_time=15,
            tags=["truyền thống"],
            is_active=True,
        )
        food.ingredients = [ing]
        self.db.add(food)
        self.db.commit()

    def tearDown(self) -> None:
        app.dependency_overrides.pop(get_db, None)
        self.db.rollback()
        self.db.close()

    def make_user(self, email, username):
        user = User(
            username=username,
            email=email,
            password_hash="x",
            role_id=1,
        )
        self.db.add(user)
        self.db.commit()
        return user

    def auth(self, token):
        return {"Authorization": f"Bearer {token}"}

    def recommend(self, token=None, budget=50000):
        headers = self.auth(token) if token else {}
        return self.client.post(
            "/decisions/food/recommend",
            json={"budget_max": budget, "meal_type": "breakfast"},
            headers=headers,
        )


class TestUserDataIsolation(AuditAuthzBaseTest):
    """C. Kiểm thử quyền truy cập dữ liệu người dùng."""

    def test_c01_user_a_reads_own_profile(self):
        r = self.client.get("/users/me", headers=self.auth(self.token_a))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["data"]["id"], self.user_a.id)
        self.assertEqual(body["data"]["email"], "usera@example.com")

    def test_c02_user_b_reads_own_profile(self):
        r = self.client.get("/users/me", headers=self.auth(self.token_b))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["data"]["id"], self.user_b.id)
        self.assertEqual(body["data"]["email"], "userb@example.com")

    def test_c03_no_endpoint_accepts_user_id_parameter(self):
        """Không có endpoint nào cho phép truyền user_id để đọc dữ liệu người khác."""
        r = self.client.get(
            "/users/me",
            params={"user_id": self.user_b.id},
            headers=self.auth(self.token_a),
        )
        self.assertEqual(r.status_code, 200)
        # Vẫn trả về profile của chính User A, không phải User B
        self.assertEqual(r.json()["data"]["id"], self.user_a.id)

    def test_c04_guest_cannot_access_profile(self):
        r = self.client.get("/users/me")
        self.assertEqual(r.status_code, 401)
        body = r.json()
        self.assertEqual(body["error_code"], "UNAUTHORIZED")
        self.assertEqual(body["message"], MSG_NO_AUTH)
        self.assertEqual(set(body.keys()), ERROR_KEYS)

    def test_c05_guest_cannot_access_history(self):
        r = self.client.get("/decisions/history")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error_code"], "UNAUTHORIZED")

    def test_c06_guest_recommend_allowed_but_not_saved(self):
        """Guest được gọi recommend (200) nhưng không lưu lịch sử."""
        r = self.recommend(token=None)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.db.query(Decision).count(), 0)

    def test_c07_user_a_recommend_saves_only_to_user_a(self):
        r = self.recommend(token=self.token_a)
        self.assertEqual(r.status_code, 200)
        records = self.db.query(Decision).all()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].user_id, self.user_a.id)
        self.assertEqual(records[0].domain, "food")

    def test_c08_user_b_recommend_saves_only_to_user_b(self):
        r = self.recommend(token=self.token_b)
        self.assertEqual(r.status_code, 200)
        records = self.db.query(Decision).all()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].user_id, self.user_b.id)

    def test_c09_user_a_history_lists_only_own_records(self):
        self.recommend(token=self.token_a)
        self.recommend(token=self.token_b)
        r = self.client.get("/decisions/history", headers=self.auth(self.token_a))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["total"], 1)
        self.assertEqual(len(body["data"]), 1)
        self.assertEqual(body["data"][0]["user_id"], self.user_a.id)

    def test_c10_user_b_history_lists_only_own_records(self):
        self.recommend(token=self.token_a)
        self.recommend(token=self.token_b)
        r = self.client.get("/decisions/history", headers=self.auth(self.token_b))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["total"], 1)
        self.assertEqual(body["data"][0]["user_id"], self.user_b.id)

    def test_c11_user_a_cannot_read_user_b_history_detail(self):
        """IDOR: User A truy cập decision_id của User B -> 404, không lộ dữ liệu."""
        self.recommend(token=self.user_b_token())
        b_record = self.db.query(Decision).filter(
            Decision.user_id == self.user_b.id
        ).first()
        self.assertIsNotNone(b_record)

        r = self.client.get(
            f"/decisions/history/{b_record.id}", headers=self.auth(self.token_a)
        )
        self.assertEqual(r.status_code, 404)
        body = r.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["error_code"], "RESOURCE_NOT_FOUND")
        self.assertNotIn("input_snapshot", body)
        self.assertNotIn("result_snapshot", body)

    def test_c12_user_b_cannot_read_user_a_history_detail(self):
        self.recommend(token=self.token_a)
        a_record = self.db.query(Decision).filter(
            Decision.user_id == self.user_a.id
        ).first()
        self.assertIsNotNone(a_record)

        r = self.client.get(
            f"/decisions/history/{a_record.id}", headers=self.auth(self.token_b)
        )
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json()["error_code"], "RESOURCE_NOT_FOUND")

    def test_c13_user_a_reads_own_history_detail(self):
        self.recommend(token=self.token_a)
        a_record = self.db.query(Decision).filter(
            Decision.user_id == self.user_a.id
        ).first()
        r = self.client.get(
            f"/decisions/history/{a_record.id}", headers=self.auth(self.token_a)
        )
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["id"], a_record.id)
        self.assertEqual(body["user_id"], self.user_a.id)

    def test_c14_nonexistent_decision_id_returns_404(self):
        r = self.client.get(
            "/decisions/history/999999", headers=self.auth(self.token_a)
        )
        self.assertEqual(r.status_code, 404)
        body = r.json()
        self.assertEqual(body["error_code"], "RESOURCE_NOT_FOUND")
        self.assertEqual(body["data"], {"resource": "Lịch sử quyết định", "id": 999999})

    def test_c15_non_positive_decision_id_returns_404(self):
        r = self.client.get(
            "/decisions/history/0", headers=self.auth(self.token_a)
        )
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json()["error_code"], "RESOURCE_NOT_FOUND")

    def test_c16_user_cannot_patch_other_user_username(self):
        """PATCH /users/me chỉ tác động tài khoản đang đăng nhập."""
        r = self.client.patch(
            "/users/me",
            json={"username": "hijacked_name"},
            headers=self.auth(self.token_a),
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"]["id"], self.user_a.id)

        self.db.refresh(self.user_b)
        self.assertEqual(self.user_b.username, "qa_user_b")

    def test_c17_patch_username_to_existing_username_returns_409(self):
        r = self.client.patch(
            "/users/me",
            json={"username": "qa_user_b"},
            headers=self.auth(self.token_a),
        )
        self.assertEqual(r.status_code, 409)
        body = r.json()
        self.assertEqual(body["error_code"], "CONFLICT")
        self.assertEqual(body["message"], "Username đã được sử dụng.")

    def test_c18_patch_profile_with_empty_body_returns_400(self):
        r = self.client.patch("/users/me", json={}, headers=self.auth(self.token_a))
        self.assertEqual(r.status_code, 400)
        body = r.json()
        self.assertEqual(body["error_code"], "BAD_REQUEST")
        self.assertEqual(body["message"], "Không có trường nào được cập nhật.")

    def test_c19_patch_profile_with_extra_field_returns_422(self):
        r = self.client.patch(
            "/users/me",
            json={"username": "valid_name", "email": "x@example.com"},
            headers=self.auth(self.token_a),
        )
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.json()["error_code"], "VALIDATION_ERROR")

    def test_c20_history_pagination_params_validated(self):
        r = self.client.get(
            "/decisions/history?limit=0", headers=self.auth(self.token_a)
        )
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.json()["error_code"], "VALIDATION_ERROR")

    def test_c21_history_pagination_limit_over_max_returns_422(self):
        r = self.client.get(
            "/decisions/history?limit=101", headers=self.auth(self.token_a)
        )
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.json()["error_code"], "VALIDATION_ERROR")

    def test_c22_history_negative_offset_returns_422(self):
        r = self.client.get(
            "/decisions/history?offset=-1", headers=self.auth(self.token_a)
        )
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.json()["error_code"], "VALIDATION_ERROR")

    def test_c23_no_role_based_forbidden_endpoint_exists(self):
        """Không có endpoint nào trả 403 (chưa triển khai phân quyền theo vai trò)."""
        forbidden = [
            ("GET", "/users/me", None),
            ("GET", "/decisions/history", None),
            ("GET", "/decisions/history/1", None),
            ("PATCH", "/users/me", {"username": "abcde"}),
        ]
        for method, path, payload in forbidden:
            with self.subTest(method=method, path=path):
                r = self.client.request(
                    method,
                    path,
                    json=payload,
                    headers=self.auth(self.token_a),
                )
                self.assertNotEqual(r.status_code, 403)

    def user_b_token(self):
        return self.token_b


if __name__ == "__main__":
    unittest.main()
