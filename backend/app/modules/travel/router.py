"""Router API cho module Travel."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.decision.router import get_optional_current_user
from app.modules.decision.service import recommend_travel
from app.modules.travel.schemas import (
    TravelRecommendRequest,
    TravelRecommendResponse,
)
from app.modules.travel.services import get_all_travel_places
from app.modules.users.models import User

router = APIRouter(prefix="/api/v1/travel", tags=["Travel"])


@router.get(
    "",
    summary="Lấy danh sách tất cả địa điểm du lịch",
)
def list_places(
    db: Session = Depends(get_db),  # noqa: B008
):
    """Trả về danh sách toàn bộ địa điểm du lịch đang hoạt động."""
    places = get_all_travel_places(db=db)
    return {"success": True, "message": "Lấy danh sách địa điểm du lịch thành công.", "data": places}


@router.post(
    "/recommend",
    response_model=TravelRecommendResponse,
    summary="Gợi ý địa điểm du lịch theo tiêu chí (WSM)",
)
def recommend(
    payload: TravelRecommendRequest,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User | None = Depends(get_optional_current_user),  # noqa: B008
) -> TravelRecommendResponse:
    """Nhận tiêu chí từ client, lọc điều kiện ngân sách/thời lượng, chấm điểm WSM, lưu lịch sử nếu đã đăng nhập và xếp hạng Top N."""
    user_id = current_user.id if isinstance(current_user, User) else None
    data, message = recommend_travel(db=db, payload=payload, user_id=user_id)
    return TravelRecommendResponse(success=True, message=message, data=data)
