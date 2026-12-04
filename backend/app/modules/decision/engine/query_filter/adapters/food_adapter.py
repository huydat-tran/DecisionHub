"""Adapter truy vấn lọc cho domain Food.

Ánh xạ các trường chuẩn của Food sang SQLAlchemy ORM (`Food`, `Ingredient`)
và hỗ trợ chuyển đổi các ràng buộc sang biểu thức SQL WHERE.
"""

from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from sqlalchemy import func
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.orm import raiseload, selectinload
from sqlalchemy.sql.elements import ColumnElement

from app.modules.decision.engine.filters import _as_list, _normalize_text
from app.modules.decision.engine.query_filter.base import BaseQueryAdapter, register_adapter
from app.modules.decision.engine.query_filter.sql_builder import (
    build_numeric_clause,
    build_text_clause,
)
from app.modules.food.models_food import Food, Ingredient


def _normalize_food_tags(raw: Any) -> list[str]:
    """Chuẩn hóa tag món ăn từ DB (JSON array hoặc chuỗi phân tách dấu phẩy)."""
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(t).strip() for t in raw if t is not None and str(t).strip()]
    if isinstance(raw, str):
        return [t.strip() for t in raw.split(",") if t.strip()]
    if isinstance(raw, (tuple, set, frozenset)):
        return [str(t).strip() for t in raw if t is not None and str(t).strip()]
    return []


class FoodQueryAdapter(BaseQueryAdapter):
    """Adapter ánh xạ truy vấn lọc cho domain Food."""

    @property
    def domain(self) -> str:
        return "food"

    @property
    def model(self) -> type:
        return Food

    def get_base_conditions(self) -> Sequence[ColumnElement[bool]]:
        return [Food.is_active.is_(True), Food.price >= 0]

    def get_order_by(self) -> Sequence[Any]:
        return [Food.id.asc()]

    def get_load_options(
        self,
        remaining_constraints: dict[str, tuple[str, Any]],
        *,
        for_exclusion: bool = False,
        all_constraints: dict[str, tuple[str, Any]] | None = None,
    ) -> Sequence[Any]:
        need_ingredients = "ingredients" in remaining_constraints or (
            for_exclusion and all_constraints is not None and "ingredients" in all_constraints
        )
        return (
            [selectinload(Food.ingredients)]
            if need_ingredients
            else [raiseload(Food.ingredients)]
        )

    def build_field_clause(
        self,
        field_name: str,
        operator: str,
        expected: Any,
        *,
        dialect_name: str,
    ) -> ColumnElement[bool] | None:
        if field_name == "price":
            return build_numeric_clause(
                Food.price, operator, expected, allow_negative=False
            )

        if field_name == "prep_time":
            return build_numeric_clause(
                Food.prep_time, operator, expected, allow_negative=False
            )

        if field_name == "meal_type":
            return build_text_clause(
                Food.meal_type, operator, expected, dialect_name=dialect_name
            )

        if field_name == "ingredients":
            if dialect_name not in ("mysql", "sqlite") or operator not in (
                "in",
                "not_in",
            ):
                return None
            values = _as_list(expected)
            if values is None:
                return None
            texts = [t for t in (_normalize_text(v) for v in values) if t]
            if not texts:
                return sa.true()

            if dialect_name == "sqlite" and not all(t.isascii() for t in texts):
                # SQLite LOWER() chỉ xử lý ASCII; giữ nguyên liệu Unicode lọc ở bộ nhớ.
                return None

            if dialect_name == "mysql":
                ing_norm: Any = func.lower(func.trim(Ingredient.name)).collate(
                    "utf8mb4_bin"
                )
                empty_val: Any = sa.literal("").collate("utf8mb4_bin")
                t_exprs = [sa.literal(t).collate("utf8mb4_bin") for t in texts]
                any_match = sa.or_(
                    *[
                        (func.locate(te, ing_norm) > 0)
                        | (func.locate(ing_norm, te) > 0)
                        for te in t_exprs
                    ]
                )
            else:
                ing_norm = func.lower(func.trim(Ingredient.name))
                empty_val = ""
                t_exprs = [sa.literal(t) for t in texts]
                any_match = sa.or_(
                    *[
                        (func.instr(ing_norm, te) > 0) | (func.instr(te, ing_norm) > 0)
                        for te in t_exprs
                    ]
                )

            ing_valid = sa.and_(Ingredient.name.is_not(None), ing_norm != empty_val)
            if operator == "not_in":
                return ~Food.ingredients.any(sa.and_(ing_valid, any_match))
            return ~Food.ingredients.any(sa.and_(ing_valid, ~any_match))

        return None

    def to_candidate_dict(self, entity: Any) -> dict[str, Any]:
        if isinstance(entity, dict):
            return entity

        cand_id = getattr(entity, "id", 0)
        raw_price = getattr(entity, "price", 0.0)
        price_val = float(raw_price) if raw_price is not None else 0.0
        ingredients_list: list[str] = []
        unloaded = (
            sa_inspect(entity).unloaded
            if hasattr(entity, "_sa_instance_state")
            else set()
        )
        f_ingredients = (
            None
            if "ingredients" in unloaded
            else getattr(entity, "ingredients", None)
        )
        if f_ingredients:
            for ing in f_ingredients:
                if isinstance(ing, str):
                    ingredients_list.append(ing)
                elif hasattr(ing, "name") and ing.name:
                    ingredients_list.append(str(ing.name))

        raw_tags = getattr(entity, "tags", None)
        tags_list = _normalize_food_tags(raw_tags)

        return {
            "id": cand_id,
            "food_id": cand_id,
            "name": getattr(entity, "name", ""),
            "price": price_val,
            "prep_time": getattr(entity, "prep_time", 0),
            "meal_type": getattr(entity, "meal_type", ""),
            "image_url": getattr(entity, "image_url", None),
            "tags": tags_list,
            "ingredients": ingredients_list,
        }


# Tự động đăng ký FoodQueryAdapter vào hệ thống
food_query_adapter = FoodQueryAdapter()
register_adapter(food_query_adapter)
