"""Pydantic schemas CRUD món ăn dành cho trang quản trị (Admin)."""

from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.food.schemas_food import (
    FoodDetailResponse,
    FoodListResponse,
    FoodOut,
    normalize_tags,
)

MealTypeLiteral = Literal["breakfast", "lunch", "dinner", "snack"]
# Cột foods.price có kiểu DECIMAL(10, 2) -> phần nguyên tối đa 8 chữ số (99,999,999 VND).
MAX_FOOD_PRICE = 99_999_999
MAX_PREP_TIME = 10_080


def normalize_ingredients(raw_ingredients: Any) -> list[str]:
    """Chuẩn hóa danh sách nguyên liệu từ list[str], list[{name}] hoặc chuỗi phẩy."""
    if raw_ingredients is None:
        return []
    if isinstance(raw_ingredients, str):
        raw_items: list[Any] = raw_ingredients.split(",")
    elif isinstance(raw_ingredients, (list, tuple, set)):
        raw_items = list(raw_ingredients)
    else:
        raise ValueError("Danh sách nguyên liệu không hợp lệ.")

    seen: set[str] = set()
    result: list[str] = []
    for item in raw_items:
        if isinstance(item, dict):
            name = str(item.get("name", "")).strip()
        elif hasattr(item, "name"):
            name = str(item.name).strip()
        else:
            name = str(item).strip()

        if not name:
            continue
        if len(name) > 150:
            raise ValueError("Tên nguyên liệu không được vượt quá 150 ký tự.")
        key = name.lower()
        if key not in seen:
            seen.add(key)
            result.append(name)
    return result


def normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def validate_image_url(value: str | None) -> str | None:
    cleaned = normalize_optional_text(value)
    if cleaned is None:
        return None
    if not (cleaned.startswith("http://") or cleaned.startswith("https://")):
        raise ValueError("URL hình ảnh phải bắt đầu bằng http:// hoặc https://.")
    return cleaned


class FoodCreate(BaseModel):
    """Payload tạo mới món ăn từ trang Admin."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=255, description="Tên món ăn")
    price: int = Field(..., ge=0, le=MAX_FOOD_PRICE, description="Giá tham khảo (VND)")
    meal_type: MealTypeLiteral = Field(..., description="Loại bữa ăn")
    prep_time: int | None = Field(
        default=None,
        ge=0,
        le=MAX_PREP_TIME,
        description="Thời gian chuẩn bị (phút)",
    )
    description: str | None = Field(default=None, max_length=1000, description="Mô tả món ăn")
    image_url: str | None = Field(default=None, max_length=500, description="URL hình ảnh")
    tags: list[str] = Field(default_factory=list, description="Danh sách nhãn")
    ingredients: list[str] = Field(default_factory=list, description="Danh sách nguyên liệu")
    is_active: bool = Field(default=True, description="Trạng thái hoạt động")

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Tên món ăn không được để trống.")
        return cleaned

    @field_validator("price", mode="before")
    @classmethod
    def coerce_price(cls, value: Any) -> Any:
        if isinstance(value, (Decimal, float)):
            return int(round(value))
        return value

    @field_validator("description", mode="before")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        return normalize_optional_text(value)

    @field_validator("image_url", mode="before")
    @classmethod
    def clean_image_url(cls, value: str | None) -> str | None:
        return validate_image_url(value)

    @field_validator("tags", mode="before")
    @classmethod
    def clean_tags(cls, value: Any) -> list[str]:
        return normalize_tags(value)

    @field_validator("ingredients", mode="before")
    @classmethod
    def clean_ingredients(cls, value: Any) -> list[str]:
        return normalize_ingredients(value)


class FoodUpdate(BaseModel):
    """Payload cập nhật món ăn từ trang Admin."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=255, description="Tên món ăn")
    price: int | None = Field(default=None, ge=0, le=MAX_FOOD_PRICE, description="Giá tham khảo (VND)")
    meal_type: MealTypeLiteral | None = Field(default=None, description="Loại bữa ăn")
    prep_time: int | None = Field(
        default=None,
        ge=0,
        le=MAX_PREP_TIME,
        description="Thời gian chuẩn bị (phút)",
    )
    description: str | None = Field(default=None, max_length=1000, description="Mô tả món ăn")
    image_url: str | None = Field(default=None, max_length=500, description="URL hình ảnh")
    tags: list[str] | None = Field(default=None, description="Danh sách nhãn")
    ingredients: list[str] | None = Field(default=None, description="Danh sách nguyên liệu")
    is_active: bool | None = Field(default=None, description="Trạng thái hoạt động")

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Tên món ăn không được để trống.")
        return cleaned

    @field_validator("price", mode="before")
    @classmethod
    def coerce_price(cls, value: Any) -> Any:
        if value is None:
            return None
        if isinstance(value, (Decimal, float)):
            return int(round(value))
        return value

    @field_validator("description", mode="before")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        return normalize_optional_text(value)

    @field_validator("image_url", mode="before")
    @classmethod
    def clean_image_url(cls, value: str | None) -> str | None:
        return validate_image_url(value)

    @field_validator("tags", mode="before")
    @classmethod
    def clean_tags(cls, value: Any) -> list[str] | None:
        if value is None:
            return None
        return normalize_tags(value)

    @field_validator("ingredients", mode="before")
    @classmethod
    def clean_ingredients(cls, value: Any) -> list[str] | None:
        if value is None:
            return None
        return normalize_ingredients(value)


class FoodDeletedData(BaseModel):
    """Dữ liệu xác nhận ID món ăn đã xoá."""

    id: int


class FoodDeleteResponse(BaseModel):
    """Response chuẩn cho API xoá món ăn."""

    success: bool = True
    message: str
    data: FoodDeletedData


__all__ = [
    "FoodCreate",
    "FoodDeleteResponse",
    "FoodDeletedData",
    "FoodDetailResponse",
    "FoodListResponse",
    "FoodOut",
    "FoodUpdate",
    "MealTypeLiteral",
]
