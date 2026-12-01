"""Router API CRUD món ăn dành cho trang quản trị (Admin)."""

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.admin.food.schemas_food import (
    FoodCreate,
    FoodDeletedData,
    FoodDeleteResponse,
    FoodDetailResponse,
    FoodListResponse,
    FoodUpdate,
)
from app.modules.admin.food.services_food import (
    create_food,
    delete_food,
    get_admin_food_detail,
    get_all_admin_foods,
    update_food,
)

# shortcut: chưa gắn Depends kiểm tra JWT role ADMIN cho các endpoint quản trị
# do Admin Console chưa nối luồng đăng nhập; bổ sung phân quyền ADMIN khi tích hợp auth.
router = APIRouter(prefix="/api/v1/admin/food", tags=["Admin - Food"])


@router.get(
    "",
    response_model=FoodListResponse,
    summary="Lấy danh sách món ăn (Admin)",
)
def list_admin_foods(
    include_inactive: bool = Query(
        default=True,
        description="Bao gồm cả món ăn tạm ngưng",
    ),
    db: Session = Depends(get_db),
) -> FoodListResponse:
    """Trả về toàn bộ danh sách món ăn cho trang quản trị."""
    foods = get_all_admin_foods(db=db, include_inactive=include_inactive)
    return FoodListResponse(message="Lấy danh sách món ăn thành công.", data=foods)


@router.get(
    "/{food_id}",
    response_model=FoodDetailResponse,
    summary="Xem chi tiết món ăn (Admin)",
)
def get_admin_food(
    food_id: int = Path(..., gt=0, description="ID món ăn"),
    db: Session = Depends(get_db),
) -> FoodDetailResponse:
    """Trả về chi tiết món ăn theo ID (bao gồm cả món tạm ngưng)."""
    food = get_admin_food_detail(db=db, food_id=food_id)
    return FoodDetailResponse(message="Lấy thông tin món ăn thành công.", data=food)


@router.post(
    "",
    response_model=FoodDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Thêm món ăn mới (Admin)",
)
def create_food_endpoint(
    payload: FoodCreate,
    db: Session = Depends(get_db),
) -> FoodDetailResponse:
    """Tạo mới món ăn kèm danh sách nhãn và nguyên liệu."""
    food = create_food(db=db, payload=payload)
    return FoodDetailResponse(message="Thêm món ăn thành công.", data=food)


@router.put(
    "/{food_id}",
    response_model=FoodDetailResponse,
    summary="Cập nhật món ăn (Admin)",
)
def update_food_endpoint(
    payload: FoodUpdate,
    food_id: int = Path(..., gt=0, description="ID món ăn"),
    db: Session = Depends(get_db),
) -> FoodDetailResponse:
    """Cập nhật thông tin món ăn theo ID."""
    food = update_food(db=db, food_id=food_id, payload=payload)
    return FoodDetailResponse(message="Cập nhật món ăn thành công.", data=food)


@router.delete(
    "/{food_id}",
    response_model=FoodDeleteResponse,
    summary="Xoá món ăn (Admin)",
)
def delete_food_endpoint(
    food_id: int = Path(..., gt=0, description="ID món ăn"),
    db: Session = Depends(get_db),
) -> FoodDeleteResponse:
    """Xoá món ăn theo ID khỏi hệ thống."""
    deleted_id = delete_food(db=db, food_id=food_id)
    return FoodDeleteResponse(
        message="Xoá món ăn thành công.",
        data=FoodDeletedData(id=deleted_id),
    )
