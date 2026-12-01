"""Kiểm thử Audit F: Các lỗi phát hiện được trong quá trình kiểm thử.

Các test case trong file này ASSERT hành vi ĐÚNG theo thiết kế, nên chúng FAIL
trên code hiện tại. Mục đích: tái hiện được lỗi, không tự sửa production code.

- F01: Travel không đọc trọng số từ DB (`decision_criteria` domain='travel')
- F02: Guest bị che giấu lỗi DB (trả 200 dữ liệu mẫu) còn user đã đăng nhập thì nhận 500
- F03: Travel recommend không lưu lịch sử quyết định và không xác thực token

Chạy trên database MySQL riêng `decision_hub_audit_test`.
"""

from decimal import Decimal
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from tests.audit_base import (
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

FOOD_RECOMMEND = "/api/v1/decisions/recommend"
TRAVEL_RECOMMEND = "/api/v1/travel/recommend"


class AuditFindingTest(unittest.TestCase):
    """Tái hiện 3 lỗi phát hiện được. Tất cả đều FAIL trên code hiện tại."""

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

    def test_f01_travel_should_use_weights_from_db(self):
        """F01: Travel phải dùng trọng số cấu hình trong `decision_criteria`.

        Hiện tại `get_travel_weights()` tồn tại nhưng không được nối vào luồng
        recommend, nên Travel luôn dùng DEFAULT_TRAVEL_CRITERIA (0.4/0.3/0.3).
        """
        self.db.add_all(
            [
                DecisionCriterion(
                    id=1,
                    domain="travel",
                    name="cost",
                    direction="min",
                    weight=Decimal("0.6000"),
                ),
                DecisionCriterion(
                    id=2,
                    domain="travel",
                    name="duration",
                    direction="min",
                    weight=Decimal("0.2000"),
                ),
                DecisionCriterion(
                    id=3,
                    domain="travel",
                    name="activities",
                    direction="max",
                    weight=Decimal("0.2000"),
                ),
            ]
        )
        self.db.commit()

        r = self.client.post(TRAVEL_RECOMMEND, json={"budget_max": 5000000})
        self.assertEqual(r.status_code, 200)
        weights = r.json()["data"]["scoring"]["weights"]
        # Mong đợi: lấy từ DB
        self.assertEqual(
            weights,
            {
                "estimated_cost": 0.6,
                "estimated_duration": 0.2,
                "activities": 0.2,
            },
        )

    def test_f02_guest_should_not_hide_db_errors(self):
        """F02: Lỗi DB không được bị che giấu với Guest (trả 200 dữ liệu mẫu).

        Router `recommend_decisions` chỉ fallback sang mock khi user_id is None,
        khiến Guest nhận dữ liệu giả mà user đã đăng nhập nhận 500.
        """
        with patch(
            "app.modules.decision.service.get_food_criteria",
            side_effect=RuntimeError("DB boom"),
        ):
            r = self.client.post(FOOD_RECOMMEND, json={"budget_max": 50000})
        self.assertEqual(r.status_code, 500)
        self.assertEqual(r.json()["error_code"], "INTERNAL_SERVER_ERROR")

    def test_f03_travel_recommend_should_save_history_for_authenticated_user(self):
        """F03: Travel recommend phải lưu lịch sử quyết định cho user đã đăng nhập.

        Hiện tại `recommend_travel` không nhận `current_user` và không gọi
        `save_decision_history`, nên lịch sử Travel không bao giờ được ghi.
        """
        user = User(
            username="qa_user_a",
            email="a@example.com",
            password_hash="x",
            role_id=1,
        )
        self.db.add(user)
        self.db.commit()
        token = create_access_token(user_id=user.id)

        r = self.client.post(
            TRAVEL_RECOMMEND,
            json={"budget_max": 500000},
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(r.status_code, 200)
        # Mong đợi: 1 bản ghi lịch sử domain='travel' thuộc user này
        records = self.db.query(Decision).all()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].user_id, user.id)
        self.assertEqual(records[0].domain, "travel")


if __name__ == "__main__":
    unittest.main()
