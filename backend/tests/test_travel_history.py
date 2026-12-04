"""Kiểm thử luồng lưu và xem lại lịch sử Travel (recommend + history + bảo mật)."""

import sys
import unittest
from decimal import Decimal
from pathlib import Path

from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.common.exceptions import ResourceNotFoundException, UnauthorizedException
from app.core.database import Base
from app.core.security import create_access_token, hash_password
from app.modules.auth.dependencies import get_current_user
from app.modules.decision.models import Decision
from app.modules.decision.router import (
    get_decision_history_detail,
    get_decision_history_list,
    get_optional_current_user,
    recommend_travel_decisions,
)
from app.modules.travel.models import TravelPlace, TravelRegion
from app.modules.travel.router import recommend as travel_recommend_endpoint
from app.modules.travel.schemas import TravelRecommendRequest
from app.modules.users.models import Role, User


class TestTravelDecisionHistory(unittest.TestCase):
    """Kiểm thử đầy đủ các kịch bản lưu & xem lại lịch sử Travel."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(bind=cls.engine)
        cls.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=cls.engine
        )

    @classmethod
    def tearDownClass(cls) -> None:
        Base.metadata.drop_all(bind=cls.engine)

    def setUp(self) -> None:
        self.db: Session = self.SessionLocal()
        self.db.query(Decision).delete()
        self.db.query(TravelPlace).delete()
        self.db.query(User).delete()
        self.db.query(Role).delete()
        self.db.commit()

        self.role_user = Role(id=1, name="USER", description="Standard User")
        self.db.add(self.role_user)
        self.db.commit()

        self.user_a = User(
            id=301,
            username="travel_user_a",
            email="travel_a@test.local",
            password_hash=hash_password("Travel@123"),
            role_id=self.role_user.id,
        )
        self.user_b = User(
            id=302,
            username="travel_user_b",
            email="travel_b@test.local",
            password_hash=hash_password("Travel@123"),
            role_id=self.role_user.id,
        )
        self.db.add_all([self.user_a, self.user_b])
        self.db.commit()

        self.token_a = create_access_token(self.user_a.id)
        self.token_b = create_access_token(self.user_b.id)

        self.places = [
            TravelPlace(
                id=1,
                name="Phố cổ Hội An",
                province_city="Quảng Nam",
                region=TravelRegion.TRUNG,
                estimated_cost=500000,
                estimated_duration=Decimal("8.0"),
                activity_type="Văn hóa lịch sử",
                highlights="Thả đèn hoa đăng, Cao lầu, Chùa Cầu",
                description="Di sản văn hóa thế giới.",
                image_url="https://example.com/hoian.jpg",
                rating=Decimal("4.8"),
                is_active=True,
            ),
            TravelPlace(
                id=2,
                name="Bà Nà Hills",
                province_city="Đà Nẵng",
                region=TravelRegion.TRUNG,
                estimated_cost=1200000,
                estimated_duration=Decimal("7.0"),
                activity_type="Vui chơi giải trí",
                highlights="Cầu Vàng, Cáp treo, Làng Pháp",
                description="Khu du lịch trên núi.",
                image_url="https://example.com/bana.jpg",
                rating=Decimal("4.6"),
                is_active=True,
            ),
            TravelPlace(
                id=3,
                name="Quần thể Tràng An",
                province_city="Ninh Bình",
                region=TravelRegion.BAC,
                estimated_cost=400000,
                estimated_duration=Decimal("5.0"),
                activity_type="Khám phá thiên nhiên",
                highlights="Đi thuyền nan, Hang động, Đền Trình",
                description="Di sản thế giới kép.",
                image_url="https://example.com/trangan.jpg",
                rating=Decimal("4.9"),
                is_active=True,
            ),
        ]
        self.db.add_all(self.places)
        self.db.commit()

    def tearDown(self) -> None:
        self.db.close()

    def _auth_user(self, token: str) -> User:
        creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
        user = get_optional_current_user(credentials=creds, db=self.db)
        assert user is not None
        return user

    def test_recommend_travel_authenticated_saves_history_and_preserves_snapshot(
        self,
    ) -> None:
        """Gợi ý Travel khi đã đăng nhập -> lưu domain='travel' với đầy đủ input & result snapshot."""
        current_a = self._auth_user(self.token_a)
        payload = TravelRecommendRequest(
            budget_max=800000,
            max_duration=10,
            region=TravelRegion.TRUNG,
            preferred_activities=["văn hóa", "đèn hoa đăng"],
            limit=5,
        )

        rec_res = travel_recommend_endpoint(
            payload=payload,
            db=self.db,
            current_user=current_a,
        )
        self.assertTrue(rec_res.success)
        self.assertEqual(len(rec_res.data.items), 1)
        self.assertEqual(rec_res.data.items[0].name, "Phố cổ Hội An")
        self.assertEqual(rec_res.data.total_excluded, 2)

        # Kiểm tra bản ghi trong bảng decisions
        saved = self.db.query(Decision).filter(Decision.user_id == self.user_a.id).all()
        self.assertEqual(len(saved), 1)
        decision = saved[0]
        self.assertEqual(decision.domain, "travel")
        self.assertEqual(decision.input_snapshot["budget_max"], 800000)
        self.assertEqual(decision.input_snapshot["region"], "Trung")
        self.assertEqual(
            decision.input_snapshot["preferred_activities"],
            ["văn hóa", "đèn hoa đăng"],
        )
        self.assertEqual(decision.result_snapshot["total"], 1)
        self.assertEqual(decision.result_snapshot["total_excluded"], 2)
        self.assertEqual(len(decision.result_snapshot["excluded_items"]), 2)
        self.assertEqual(decision.result_snapshot["items"][0]["rank"], 1)
        self.assertEqual(
            decision.result_snapshot["items"][0]["score"],
            rec_res.data.items[0].score,
        )

        # Sửa giá địa điểm trong DB để chứng minh Xem lại trả về snapshot cũ, không tính lại
        place = self.db.query(TravelPlace).filter(TravelPlace.id == 1).first()
        assert place is not None
        place.estimated_cost = 9999999
        self.db.commit()

        # Lấy danh sách lịch sử
        list_res = get_decision_history_list(
            limit=20,
            offset=0,
            db=self.db,
            current_user=current_a,
        )
        self.assertEqual(list_res.total, 1)
        self.assertEqual(list_res.items[0].domain, "travel")

        # Lấy chi tiết lịch sử -> không tạo thêm bản ghi mới & giữ đúng snapshot cũ
        detail_res = get_decision_history_detail(
            decision_id=decision.id,
            db=self.db,
            current_user=current_a,
        )
        self.assertEqual(detail_res.domain, "travel")
        self.assertEqual(
            detail_res.result_snapshot["items"][0]["estimated_cost"], 500000
        )
        self.assertEqual(self.db.query(Decision).count(), 1)

    def test_recommend_travel_via_decisions_endpoint_also_saves_history(self) -> None:
        """Endpoint /decisions/travel/recommend cũng lưu lịch sử khi đã đăng nhập."""
        current_a = self._auth_user(self.token_a)
        res = recommend_travel_decisions(
            payload=TravelRecommendRequest(budget_max=1000000, limit=3),
            db=self.db,
            current_user=current_a,
        )
        self.assertTrue(res.success)
        saved = self.db.query(Decision).filter(Decision.user_id == self.user_a.id).all()
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].domain, "travel")

    def test_recommend_travel_guest_does_not_save_history(self) -> None:
        """Guest gọi recommend Travel -> thành công nhưng không lưu vào bảng decisions."""
        guest = get_optional_current_user(credentials=None, db=self.db)
        self.assertIsNone(guest)
        res = travel_recommend_endpoint(
            payload=TravelRecommendRequest(limit=5),
            db=self.db,
            current_user=guest,
        )
        self.assertTrue(res.success)
        self.assertEqual(self.db.query(Decision).count(), 0)

    def test_recommend_travel_empty_result_saves_history_with_exclusions(self) -> None:
        """Gợi ý Travel không có địa điểm phù hợp -> vẫn lưu lịch sử với items=[] và excluded_items."""
        current_a = self._auth_user(self.token_a)
        res = travel_recommend_endpoint(
            payload=TravelRecommendRequest(budget_max=10000, limit=5),
            db=self.db,
            current_user=current_a,
        )
        self.assertTrue(res.success)
        self.assertEqual(res.data.items, [])

        saved = self.db.query(Decision).filter(Decision.user_id == self.user_a.id).first()
        self.assertIsNotNone(saved)
        assert saved is not None
        self.assertEqual(saved.domain, "travel")
        self.assertEqual(saved.result_snapshot["items"], [])
        self.assertFalse(saved.result_snapshot["has_valid_candidates"])
        self.assertEqual(saved.result_snapshot["total_excluded"], 3)

    def test_other_user_cannot_view_travel_history_detail_and_unauth_blocked(
        self,
    ) -> None:
        """User B không thể xem chi tiết lịch sử Travel của User A (404), chưa đăng nhập -> 401."""
        current_a = self._auth_user(self.token_a)
        current_b = self._auth_user(self.token_b)

        travel_recommend_endpoint(
            payload=TravelRecommendRequest(budget_max=800000, limit=5),
            db=self.db,
            current_user=current_a,
        )
        decision = (
            self.db.query(Decision).filter(Decision.user_id == self.user_a.id).first()
        )
        self.assertIsNotNone(decision)
        assert decision is not None

        # User B xem danh sách -> rỗng
        list_b = get_decision_history_list(
            limit=20, offset=0, db=self.db, current_user=current_b
        )
        self.assertEqual(list_b.total, 0)

        # User B cố xem chi tiết của User A -> 404 ResourceNotFoundException
        with self.assertRaises(ResourceNotFoundException) as ctx_404:
            get_decision_history_detail(
                decision_id=decision.id, db=self.db, current_user=current_b
            )
        self.assertEqual(ctx_404.exception.status_code, 404)

        # Chưa đăng nhập -> 401 UnauthorizedException
        with self.assertRaises(UnauthorizedException) as ctx_401:
            get_current_user(credentials=None, db=self.db)
        self.assertEqual(ctx_401.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
