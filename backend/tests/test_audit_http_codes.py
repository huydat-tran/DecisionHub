"""Kiểm thử Audit E: HTTP status code 400/401/403/404/422 trên luồng Food và Travel.

Chạy trên database MySQL riêng `decision_hub_audit_test`.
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
from app.modules.travel.models import TravelPlace, TravelRegion
from app.modules.users.models import Role, User

FOOD_RECOMMEND = "/api/v1/decisions/recommend"
FOOD_LIST = "/api/v1/food"
FOOD_DETAIL = "/api/v1/food/{food_id}"
TRAVEL_RECOMMEND = "/api/v1/travel/recommend"


class AuditHttpBaseTest(unittest.TestCase):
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
        self.db.query(TravelPlace).delete()
        self.db.commit()

        self.db.add(Role(id=1, name="USER", description="Standard User"))
        self.db.commit()

    def tearDown(self) -> None:
        app.dependency_overrides.pop(get_db, None)
        self.db.rollback()
        self.db.close()

    def assert_error_shape(self, response, expected_status, expected_code=None):
        self.assertEqual(response.status_code, expected_status)
        body = response.json()
        self.assertEqual(set(body.keys()), ERROR_KEYS)
        self.assertFalse(body["success"])
        self.assertIsInstance(body["message"], str)
        self.assertTrue(body["message"])
        self.assertIsInstance(body["path"], str)
        if expected_code:
            self.assertEqual(body["error_code"], expected_code)
        return body


class TestFoodErrorCodes(AuditHttpBaseTest):
    """E. Xử lý lỗi 400/401/403/404/422 trên Food."""

    def test_e01_food_list_returns_200(self):
        r = self.client.get(FOOD_LIST)
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertTrue(body["success"])
        self.assertIsInstance(body["data"], list)

    def test_e02_food_detail_not_found_returns_404(self):
        r = self.client.get(FOOD_DETAIL.format(food_id=999999))
        body = self.assert_error_shape(r, 404, "RESOURCE_NOT_FOUND")
        self.assertEqual(body["data"], {"resource": "Món ăn", "id": 999999})

    def test_e03_food_detail_invalid_id_returns_422(self):
        """food_id phải là int > 0 (Path(..., gt=0)) → 422."""
        r = self.client.get(FOOD_DETAIL.format(food_id=0))
        self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        self.assertIn("path.food_id", [e["field"] for e in r.json()["errors"]])

    def test_e04_food_detail_non_numeric_id_returns_422(self):
        r = self.client.get("/api/v1/food/abc")
        self.assert_error_shape(r, 422, "VALIDATION_ERROR")

    def test_e05_food_detail_negative_id_returns_422(self):
        r = self.client.get(FOOD_DETAIL.format(food_id=-5))
        self.assert_error_shape(r, 422, "VALIDATION_ERROR")

    def test_e06_recommend_missing_budget_returns_422(self):
        r = self.client.post(FOOD_RECOMMEND, json={})
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        self.assertIn("body.budget_max", [e["field"] for e in body["errors"]])

    def test_e07_recommend_zero_budget_returns_422(self):
        r = self.client.post(FOOD_RECOMMEND, json={"budget_max": 0})
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        matched = [e for e in body["errors"] if e["field"] == "body.budget_max"]
        self.assertTrue(matched)
        self.assertIn("lớn hơn 0", matched[0]["message"])

    def test_e08_recommend_negative_budget_returns_422(self):
        r = self.client.post(FOOD_RECOMMEND, json={"budget_max": -10000})
        self.assert_error_shape(r, 422, "VALIDATION_ERROR")

    def test_e09_recommend_float_budget_returns_422(self):
        r = self.client.post(FOOD_RECOMMEND, json={"budget_max": 50000.5})
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        matched = [e for e in body["errors"] if e["field"] == "body.budget_max"]
        self.assertTrue(matched)
        self.assertIn("số nguyên", matched[0]["message"])

    def test_e10_recommend_invalid_meal_type_returns_422(self):
        r = self.client.post(
            FOOD_RECOMMEND, json={"budget_max": 50000, "meal_type": "brunch"}
        )
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        self.assertIn("body.meal_type", [e["field"] for e in body["errors"]])

    def test_e11_recommend_extra_field_returns_422(self):
        """extra='forbid' chặn client tự chèn user_id để giả mạo."""
        r = self.client.post(
            FOOD_RECOMMEND, json={"budget_max": 50000, "user_id": 999}
        )
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        self.assertIn("body.user_id", [e["field"] for e in body["errors"]])

    def test_e12_recommend_limit_out_of_range_returns_422(self):
        for limit in (0, 21, -1):
            with self.subTest(limit=limit):
                r = self.client.post(
                    FOOD_RECOMMEND, json={"budget_max": 50000, "limit": limit}
                )
                self.assert_error_shape(r, 422, "VALIDATION_ERROR")

    def test_e13_recommend_max_prep_time_zero_returns_422(self):
        r = self.client.post(
            FOOD_RECOMMEND, json={"budget_max": 50000, "max_prep_time": 0}
        )
        self.assert_error_shape(r, 422, "VALIDATION_ERROR")

    def test_e14_recommend_with_invalid_token_returns_401(self):
        r = self.client.post(
            FOOD_RECOMMEND,
            json={"budget_max": 50000},
            headers={"Authorization": "Bearer invalid.token.value"},
        )
        body = self.assert_error_shape(r, 401, "UNAUTHORIZED")
        self.assertEqual(body["message"], "Access token không hợp lệ hoặc đã hết hạn.")

    def test_e15_recommend_without_token_allowed_for_guest(self):
        """Endpoint recommend cho phép Guest → 200, không phải 401."""
        r = self.client.post(FOOD_RECOMMEND, json={"budget_max": 50000})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["success"])

    def test_e16_unknown_route_returns_404_standard_format(self):
        r = self.client.get("/api/v1/khong-ton-tai-abc")
        body = self.assert_error_shape(r, 404, "NOT_FOUND")
        self.assertEqual(body["path"], "/api/v1/khong-ton-tai-abc")

    def test_e17_method_not_allowed_returns_405_standard_format(self):
        r = self.client.post(FOOD_LIST, json={})
        body = self.assert_error_shape(r, 405, "METHOD_NOT_ALLOWED")
        self.assertEqual(body["path"], FOOD_LIST)

    def test_e18_food_detail_of_inactive_food_returns_404(self):
        food = Food(
            id=1,
            name="Món ẩn",
            price=Decimal("20000.00"),
            meal_type="lunch",
            prep_time=10,
            is_active=False,
        )
        self.db.add(food)
        self.db.commit()
        r = self.client.get(FOOD_DETAIL.format(food_id=1))
        self.assert_error_shape(r, 404, "RESOURCE_NOT_FOUND")

    def test_e19_food_detail_of_active_food_returns_200(self):
        food = Food(
            id=2,
            name="Phở bò",
            price=Decimal("45000.00"),
            meal_type="breakfast",
            prep_time=15,
            tags=["truyền thống"],
            is_active=True,
        )
        self.db.add(food)
        self.db.commit()
        r = self.client.get(FOOD_DETAIL.format(food_id=2))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["data"]["name"], "Phở bò")
        self.assertNotIn("password_hash", body["data"])

    def test_e20_invalid_hard_constraint_config_returns_400(self):
        """Cấu hình hard_constraints sai (field_name không thuộc domain) → 400 BAD_REQUEST."""
        self.db.add(
            HardConstraint(
                id=1,
                domain="food",
                name="Cấu hình sai",
                field_name="field_khong_hop_le",
                operator="<=",
                is_active=True,
            )
        )
        self.db.commit()
        r = self.client.post(FOOD_RECOMMEND, json={"budget_max": 50000})
        body = self.assert_error_shape(r, 400, "BAD_REQUEST")
        self.assertIn("Cấu hình điều kiện lọc không hợp lệ", body["message"])


class TestTravelErrorCodes(AuditHttpBaseTest):
    """E. Xử lý lỗi 400/401/403/404/422 trên Travel."""

    def test_e30_travel_recommend_returns_200(self):
        r = self.client.post(TRAVEL_RECOMMEND, json={"budget_max": 500000})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertTrue(body["success"])
        self.assertIn("items", body["data"])
        self.assertIn("scoring", body["data"])

    def test_e31_travel_empty_body_returns_200(self):
        """Travel cho phép body rỗng (mọi filter đều optional)."""
        r = self.client.post(TRAVEL_RECOMMEND, json={})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["success"])

    def test_e32_travel_negative_budget_returns_422(self):
        r = self.client.post(TRAVEL_RECOMMEND, json={"budget_max": -1})
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        self.assertIn("body.budget_max", [e["field"] for e in body["errors"]])

    def test_e33_travel_negative_duration_returns_422(self):
        r = self.client.post(TRAVEL_RECOMMEND, json={"max_duration": -2})
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        self.assertIn("body.max_duration", [e["field"] for e in body["errors"]])

    def test_e34_travel_invalid_region_returns_422(self):
        r = self.client.post(TRAVEL_RECOMMEND, json={"region": "Miền Nam"})
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        self.assertIn("body.region", [e["field"] for e in body["errors"]])

    def test_e35_travel_valid_region_returns_200(self):
        for region in ("Bắc", "Trung", "Nam", "Tây Nguyên", "Tây Nam Bộ"):
            with self.subTest(region=region):
                r = self.client.post(TRAVEL_RECOMMEND, json={"region": region})
                self.assertEqual(r.status_code, 200)

    def test_e36_travel_limit_out_of_range_returns_422(self):
        for limit in (0, 21):
            with self.subTest(limit=limit):
                r = self.client.post(TRAVEL_RECOMMEND, json={"limit": limit})
                self.assert_error_shape(r, 422, "VALIDATION_ERROR")

    def test_e37_travel_extra_field_returns_422(self):
        r = self.client.post(
            TRAVEL_RECOMMEND, json={"budget_max": 500000, "user_id": 999}
        )
        body = self.assert_error_shape(r, 422, "VALIDATION_ERROR")
        self.assertIn("body.user_id", [e["field"] for e in body["errors"]])

    def test_e38_travel_invalid_type_budget_returns_422(self):
        r = self.client.post(TRAVEL_RECOMMEND, json={"budget_max": "abc"})
        self.assert_error_shape(r, 422, "VALIDATION_ERROR")

    def test_e39_travel_no_auth_required_returns_200(self):
        """Travel recommend không yêu cầu xác thực → Guest vẫn gọi được."""
        r = self.client.post(TRAVEL_RECOMMEND, json={})
        self.assertEqual(r.status_code, 200)

    def test_e40_travel_with_invalid_token_still_allowed(self):
        """get_optional_current_user chỉ áp dụng cho Food; Travel không nhận token."""
        r = self.client.post(
            TRAVEL_RECOMMEND,
            json={"budget_max": 500000},
            headers={"Authorization": "Bearer invalid.token.value"},
        )
        self.assertEqual(r.status_code, 200)

    def test_e41_travel_unknown_route_returns_404(self):
        r = self.client.get("/api/v1/travel/khong-ton-tai")
        self.assert_error_shape(r, 404, "NOT_FOUND")

    def test_e42_travel_method_not_allowed_returns_405(self):
        # GET /api/v1/travel/recommend: path có tồn tại nhưng sai method -> 405
        r = self.client.get(TRAVEL_RECOMMEND)
        self.assert_error_shape(r, 405, "METHOD_NOT_ALLOWED")

        r = self.client.put(TRAVEL_RECOMMEND, json={})
        self.assert_error_shape(r, 405, "METHOD_NOT_ALLOWED")

    def test_e43_travel_impossible_filter_returns_200_with_empty_items(self):
        """Không có địa điểm nào thỏa mãn → vẫn 200, items rỗng + excluded_items."""
        self.db.add(
            TravelPlace(
                id=1,
                name="Địa điểm test",
                province_city="Hà Nội",
                region=TravelRegion.BAC,
                estimated_cost=100000,
                estimated_duration=Decimal("2.0"),
                activity_type="Khám phá",
                highlights="Có tham quan",
                is_active=True,
            )
        )
        self.db.commit()
        r = self.client.post(TRAVEL_RECOMMEND, json={"budget_max": 1})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["data"]["items"], [])
        self.assertEqual(body["data"]["total_excluded"], 1)
        self.assertIn("Không có địa điểm nào thỏa mãn", body["message"])

    def test_e44_travel_no_403_endpoint_exists(self):
        """Hiện chưa có endpoint nào sinh 403 (chưa triển khai phân quyền theo vai trò)."""
        r = self.client.post(TRAVEL_RECOMMEND, json={"budget_max": 500000})
        self.assertNotEqual(r.status_code, 403)


if __name__ == "__main__":
    unittest.main()
