"""Router tổng hợp cho khu vực quản trị (Admin Module)."""

from fastapi import APIRouter

from app.modules.admin.travel_router import router as travel_router

router = APIRouter(prefix="/api/v1/admin")
router.include_router(travel_router)
