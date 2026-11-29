"""Adapter ánh xạ các field chuẩn của domain Food sang ORM Food/Ingredient."""

from typing import Any

import sqlalchemy as sa
from sqlalchemy import func
from sqlalchemy.orm import raiseload, selectinload
from sqlalchemy.sql.elements import ColumnElement

from app.modules.decision.engine.filters import _as_list, _normalize_text
from app.modules.decision.engine.query_filter.base import QueryFilterAdapter
from app.modules.food.models_food import Food, Ingredient


class FoodQueryFilterAdapter(QueryFilterAdapter):
    """Adapter chuyển Hard Constraints của domain `food` sang cột/biểu thức Food ORM."""

    domain = "food"
    model = Food

    _COLUMN_MAP: dict[str, Any] = {
        "price": Food.price,
        "prep_time": Food.prep_time,
        "meal_type": Food.meal_type,
    }

    def base_condition(self) -> ColumnElement[bool]:
        return sa.and_(Food.is_active.is_(True), Food.price >= 0)

    def id_column(self) -> Any:
        return Food.id

    def get_column(self, field_name: str) -> Any | None:
        return self._COLUMN_MAP.get(field_name)

    def build_custom_clause(
        self,
        field_name: str,
        operator: str,
        expected: Any,
        *,
        dialect_name: str,
    ) -> ColumnElement[bool] | None:
        if field_name != "ingredients":
            return None
        if dialect_name not in ("mysql", "sqlite") or operator not in ("in", "not_in"):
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
            ing_norm: Any = func.lower(func.trim(Ingredient.name)).collate("utf8mb4_bin")
            empty_val: Any = sa.literal("").collate("utf8mb4_bin")
            t_exprs = [sa.literal(t).collate("utf8mb4_bin") for t in texts]
            any_match = sa.or_(
                *[
                    (func.locate(te, ing_norm) > 0) | (func.locate(ing_norm, te) > 0)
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

    def load_options(self, required_fields: set[str]) -> list[Any]:
        if "ingredients" in required_fields:
            return [selectinload(Food.ingredients)]
        return [raiseload(Food.ingredients)]
