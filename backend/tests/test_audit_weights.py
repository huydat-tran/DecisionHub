"""Kiểm thử Audit D: Validation trọng số (weights) cho luồng Food và Travel.

Nguồn quy tắc weights (đối chiếu từ source code):
- Food: `app/modules/decision/schema.py` -> `WeightsInput`
  - mỗi trọng số trong [0.0, 1.0], không âm, phải hữu hạn, không phải boolean
  - TỔNG 3 trọng số phải bằng 1.0 (sai số 1e-6)
- Food weights lưu ở DB: bảng `decision_criteria` (domain='food'), fallback
  price=0.40 / preference=0.35 / prep_time=0.25
- Travel: `app/modules/decision/engine/query_filter/adapters/travel_adapter.py` -> `_normalize_custom_weights`
  - mỗi trọng số trong [0, 1], tổng phải bằng 1.0
  - Travel KHÔNG có trường `weights` trong `TravelRecommendRequest` → trọng số
    Travel lấy cố định từ `decision_criteria` domain='travel'
    (cost=0.40 / duration=0.30 / activities=0.30)
- `app/modules/decision/engine/calculator.py` -> `validate_weights`: tổng phải = 1.0

Chạy trên database MySQL riêng `decision_hub_audit_test`.
"""

from decimal import Decimal
from pathlib import Path
import sys
import unittest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from pydantic import ValidationError

from tests.audit_base import (
    build_engine,
    drop_test_database,
    make_session_factory,
)

from app.core.database import get_db
from app.main import app
from app.modules.decision.models import (
    Decision,
    DecisionCriterion,
    DecisionResult,
    HardConstraint,
)
from app.modules.food.models_food import Food, FoodIngredient, Ingredient
from app.modules.decision.schema import WeightsInput
from app.modules.users.models import Role, User

FOOD_ENDPOINT = "/api/v1/decisions/recommend"
TRAVEL_ENDPOINT = "/api/v1/travel/recommend"


class AuditWeightsBaseTest(unittest.TestCase):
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

    def seed_criteria(self, domain="food", rows=None):
        if rows is None:
            if domain == "food":
                rows = [
                    ("Giá", "min", "0.4000"),
                    ("Mức phù hợp nhu cầu/khẩu vị", "max", "0.3500"),
                    ("Thời gian chuẩn bị", "min", "0.2500"),
                ]
            else:
                rows = [
                    ("cost", "min", "0.4000"),
                    ("duration", "min", "0.3000"),
                    ("activities", "max", "0.3000"),
                ]
        start = (self.db.query(DecisionCriterion).count() or 0) + 1
        for i, (name, direction, weight) in enumerate(rows, start=start):
            self.db.add(
                DecisionCriterion(
                    id=i,
                    domain=domain,
                    name=name,
                    direction=direction,
                    weight=Decimal(weight),
                )
            )
        self.db.commit()

    def seed_food(self):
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


class TestFoodWeightsValidation(AuditWeightsBaseTest):
    """D. Validation weights cho luồng Food (POST /api/v1/decisions/recommend)."""

    def _assert_422(self, payload, expected_field, msg_substr=None):
        r = self.client.post(FOOD_ENDPOINT, json=payload)
        self.assertEqual(r.status_code, 422)
        body = r.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["error_code"], "VALIDATION_ERROR")
        self.assertEqual(body["message"], "Dữ liệu đầu vào không hợp lệ")
        self.assertIsInstance(body["errors"], list)
        matched = [e for e in body["errors"] if e["field"] == expected_field]
        self.assertTrue(
            matched, f"Không thấy field {expected_field!r}: {body['errors']}"
        )
        if msg_substr:
            self.assertTrue(
                any(msg_substr in str(e.get("message", "")) for e in matched),
                f"{matched!r} không chứa {msg_substr!r}",
            )
        return body

    # --- hợp lệ ---
    def test_d01_valid_weights_sum_one_returns_200(self):
        self.seed_criteria()
        self.seed_food()
        for weights in (
            {"price": 0.4, "preference": 0.35, "prep_time": 0.25},
            {"price": 0.33, "preference": 0.33, "prep_time": 0.34},
            {"price": 0.0, "preference": 1.0, "prep_time": 0.0},
            {"price": 1.0, "preference": 0.0, "prep_time": 0.0},
        ):
            with self.subTest(weights=weights):
                r = self.client.post(
                    FOOD_ENDPOINT,
                    json={"budget_max": 50000, "weights": weights},
                )
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.json()["scoring"]["weights"], weights)

    def test_d02_omitted_weights_uses_db_weights(self):
        """Không gửi weights -> lấy từ `decision_criteria` trong DB."""
        self.seed_criteria()
        self.seed_food()
        r = self.client.post(FOOD_ENDPOINT, json={"budget_max": 50000})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(
            r.json()["scoring"]["weights"],
            {"price": 0.4, "preference": 0.35, "prep_time": 0.25},
        )

    def test_d03_empty_db_falls_back_to_default_weights(self):
        """DB rỗng -> dùng fallback price/preference/prep_time."""
        self.seed_food()
        r = self.client.post(FOOD_ENDPOINT, json={"budget_max": 50000})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(
            r.json()["scoring"]["weights"],
            {"price": 0.4, "preference": 0.35, "prep_time": 0.25},
        )

    # --- không hợp lệ ---
    def test_d04_negative_weight_returns_422(self):
        self._assert_422(
            {"budget_max": 50000, "weights": {"price": -0.1, "preference": 0.6, "prep_time": 0.5}},
            "body.weights.price",
            "không được âm",
        )

    def test_d05_zero_weight_is_valid_when_sum_is_one(self):
        """Trọng số bằng 0 là hợp lệ nếu tổng vẫn bằng 1.0."""
        self.seed_criteria()
        self.seed_food()
        r = self.client.post(
            FOOD_ENDPOINT,
            json={
                "budget_max": 50000,
                "weights": {"price": 0.5, "preference": 0.5, "prep_time": 0.0},
            },
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["scoring"]["weights"]["prep_time"], 0.0)

    def test_d06_all_zero_weights_returns_422(self):
        self._assert_422(
            {"budget_max": 50000, "weights": {"price": 0.0, "preference": 0.0, "prep_time": 0.0}},
            "body.weights",
            "Tổng trọng số phải bằng 1.0",
        )

    def test_d07_weight_over_one_returns_422(self):
        self._assert_422(
            {"budget_max": 50000, "weights": {"price": 1.2, "preference": 0.0, "prep_time": 0.0}},
            "body.weights.price",
            "không được vượt quá 1.0",
        )

    def test_d08_weight_sum_not_one_returns_422(self):
        for weights in (
            {"price": 0.3, "preference": 0.3, "prep_time": 0.3},
            {"price": 0.5, "preference": 0.4, "prep_time": 0.3},
            {"price": 0.5, "preference": 0.5, "prep_time": 0.5},
        ):
            with self.subTest(weights=weights):
                self._assert_422(
                    {"budget_max": 50000, "weights": weights},
                    "body.weights",
                    "Tổng trọng số phải bằng 1.0",
                )

    def test_d09_non_numeric_weight_returns_422(self):
        self._assert_422(
            {"budget_max": 50000, "weights": {"price": "abc", "preference": 0.5, "prep_time": 0.5}},
            "body.weights.price",
            "số thực hợp lệ",
        )

    def test_d10_boolean_weight_returns_422(self):
        self._assert_422(
            {"budget_max": 50000, "weights": {"price": True, "preference": 0.0, "prep_time": 0.0}},
            "body.weights.price",
            "boolean",
        )

    def test_d11_null_weight_returns_422(self):
        self._assert_422(
            {"budget_max": 50000, "weights": {"price": None, "preference": 0.5, "prep_time": 0.5}},
            "body.weights.price",
            "không được để trống",
        )

    def test_d12_missing_required_weight_returns_422(self):
        self._assert_422(
            {"budget_max": 50000, "weights": {"price": 0.5, "preference": 0.5}},
            "body.weights.prep_time",
        )

    def test_d13_extra_weight_field_returns_422(self):
        self._assert_422(
            {
                "budget_max": 50000,
                "weights": {
                    "price": 0.4,
                    "preference": 0.35,
                    "prep_time": 0.25,
                    "extra": 0.0,
                },
            },
            "body.weights.extra",
        )

    def test_d14_non_finite_weight_returns_422(self):
        for raw in ("nan", "inf", "-inf"):
            with self.subTest(raw=raw):
                self._assert_422(
                    {
                        "budget_max": 50000,
                        "weights": {"price": raw, "preference": 0.5, "prep_time": 0.5},
                    },
                    "body.weights.price",
                    "hữu hạn",
                )

    def test_d15_weights_none_falls_back_to_default(self):
        self.seed_criteria()
        self.seed_food()
        r = self.client.post(
            FOOD_ENDPOINT, json={"budget_max": 50000, "weights": None}
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(
            r.json()["scoring"]["weights"],
            {"price": 0.4, "preference": 0.35, "prep_time": 0.25},
        )

    def test_d16_schema_raises_validation_error_directly(self):
        """Validation cũng chặn được ở tầng schema (không chỉ HTTP)."""
        with self.assertRaises(ValidationError):
            WeightsInput(price=-0.1, preference=0.6, prep_time=0.5)
        with self.assertRaises(ValidationError):
            WeightsInput(price=0.3, preference=0.3, prep_time=0.3)
        with self.assertRaises(ValidationError):
            WeightsInput(price=1.5, preference=0.0, prep_time=0.0)


class TestTravelWeightsValidation(AuditWeightsBaseTest):
    """D. Validation weights cho luồng Travel (POST /api/v1/travel/recommend)."""

    def test_d20_travel_request_has_no_weights_field(self):
        """Travel KHÔNG hỗ trợ trọng số tùy chỉnh → extra field bị chặn 422."""
        r = self.client.post(
            TRAVEL_ENDPOINT,
            json={
                "budget_max": 500000,
                "weights": {"estimated_cost": 0.4, "estimated_duration": 0.3, "activities": 0.3},
            },
        )
        self.assertEqual(r.status_code, 422)
        body = r.json()
        self.assertEqual(body["error_code"], "VALIDATION_ERROR")
        self.assertIn("body.weights", [e["field"] for e in body["errors"]])

    def test_d21_travel_uses_db_criteria_weights(self):
        self.seed_criteria(domain="travel")
        r = self.client.post(TRAVEL_ENDPOINT, json={"budget_max": 500000})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["data"]["scoring"]["method"], "WSM")
        self.assertEqual(
            body["data"]["scoring"]["weights"],
            {
                "estimated_cost": 0.4,
                "estimated_duration": 0.3,
                "activities": 0.3,
            },
        )

    def test_d22_travel_empty_db_uses_default_weights(self):
        r = self.client.post(TRAVEL_ENDPOINT, json={"budget_max": 500000})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(
            r.json()["data"]["scoring"]["weights"],
            {
                "estimated_cost": 0.4,
                "estimated_duration": 0.3,
                "activities": 0.3,
            },
        )

    def test_d23_food_and_travel_weight_sets_are_separate(self):
        """Food và Travel dùng hai bộ trọng số khác nhau trong DB."""
        self.seed_criteria(domain="food")
        self.seed_criteria(domain="travel")
        food_r = self.client.post(FOOD_ENDPOINT, json={"budget_max": 50000})
        travel_r = self.client.post(TRAVEL_ENDPOINT, json={"budget_max": 500000})
        food_w = food_r.json()["scoring"]["weights"]
        travel_w = travel_r.json()["data"]["scoring"]["weights"]
        self.assertNotEqual(food_w, travel_w)
        self.assertEqual(set(food_w) & set(travel_w), set())

    def test_d24_travel_normalize_custom_weights_rejects_invalid_sum(self):
        """Kiểm tra trực tiếp quy tắc của `_normalize_custom_weights`."""
        from app.modules.decision.engine.query_filter.adapters.travel_adapter import (
            _normalize_custom_weights,
        )

        with self.assertRaises(ValueError) as ctx:
            _normalize_custom_weights({"estimated_cost": 0.5, "estimated_duration": 0.3})
        self.assertIn("1.0", str(ctx.exception))

        with self.assertRaises(ValueError) as ctx:
            _normalize_custom_weights({"estimated_cost": -0.1})
        self.assertIn("[0, 1]", str(ctx.exception))

        ok = _normalize_custom_weights(
            {"estimated_cost": 0.4, "estimated_duration": 0.3, "activities": 0.3}
        )
        self.assertEqual(
            ok,
            {
                "estimated_cost": 0.4,
                "estimated_duration": 0.3,
                "activities": 0.3,
            },
        )


if __name__ == "__main__":
    unittest.main()
