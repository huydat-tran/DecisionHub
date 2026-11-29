"""Chuyển đổi Hard Constraints đã chuẩn hóa sang biểu thức SQLAlchemy theo domain.

Không chứa quy tắc Hard Constraints viết riêng: sử dụng trực tiếp cấu hình từ
`hard_constraint_fields.py` và các helper chuẩn hóa từ `engine/filters.py` để
đảm bảo SQL và Python có cùng ngữ nghĩa so sánh.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

import sqlalchemy as sa
from sqlalchemy import func
from sqlalchemy.sql.elements import ColumnElement

from app.modules.decision.engine.filters import (
    Constraints,
    _as_list,
    _normalize_text,
    _to_number,
)
from app.modules.decision.engine.query_filter.base import QueryFilterAdapter
from app.modules.decision.hard_constraint_fields import (
    get_field_kind,
    validate_constraint,
)


@dataclass(frozen=True)
class SQLFilterPlan:
    """Kết quả phân tách Hard Constraints thành phần chạy ở SQL và phần giữ lại cho Python."""

    sql_clauses: list[ColumnElement[bool]]
    applied_constraints: Constraints
    remaining_constraints: Constraints


def _build_number_clause(
    col: Any,
    operator: str,
    expected: Any,
) -> ColumnElement[bool] | None:
    """Dịch điều kiện kiểu số sang SQLAlchemy với cùng ngữ nghĩa của `filters.py`."""
    guards = [col.is_not(None), col >= 0]

    if operator in ("in", "not_in"):
        values = _as_list(expected)
        if values is None:
            return None
        parsed = [_to_number(v) for v in values]
        if any(num is None for num in parsed):
            return None
        nums: list[Decimal | float] = [
            Decimal(str(v))
            if isinstance(v, (int, Decimal)) and not isinstance(v, bool)
            else float(num)
            for v, num in zip(values, parsed)
            if num is not None
        ]
        if not nums:
            return sa.false() if operator == "in" else sa.and_(*guards)
        cmp_expr = col.in_(nums) if operator == "in" else col.not_in(nums)
        return sa.and_(*guards, cmp_expr)

    num = _to_number(expected)
    if num is None:
        return None
    bound: Decimal | float = (
        Decimal(str(expected))
        if isinstance(expected, (int, Decimal)) and not isinstance(expected, bool)
        else num
    )
    if operator == "<=":
        return sa.and_(*guards, col <= bound)
    if operator == ">=":
        return sa.and_(*guards, col >= bound)
    if operator == "=":
        return sa.and_(*guards, col == bound)
    if operator == "!=":
        return sa.and_(*guards, col != bound)
    return None


def _build_text_clause(
    col: Any,
    operator: str,
    expected: Any,
    *,
    dialect_name: str,
) -> ColumnElement[bool] | None:
    """Dịch điều kiện kiểu text sang SQLAlchemy với chuẩn hóa chữ thường và trim."""
    norm_col = func.lower(func.trim(col))
    guards = [col.is_not(None), func.trim(col) != ""]

    if operator in ("in", "not_in"):
        values = _as_list(expected)
        if values is None:
            return None
        texts = [t for t in (_normalize_text(v) for v in values) if t]
        if not texts:
            return sa.false() if operator == "in" else sa.and_(*guards)
        if dialect_name == "sqlite" and not all(t.isascii() for t in texts):
            return None
        if dialect_name == "mysql" and not all(t.isascii() for t in texts):
            norm_expr: Any = norm_col.collate("utf8mb4_bin")
            target_vals: list[Any] = [sa.literal(t).collate("utf8mb4_bin") for t in texts]
        else:
            norm_expr = norm_col
            target_vals = texts
        cmp_expr = (
            norm_expr.in_(target_vals)
            if operator == "in"
            else norm_expr.not_in(target_vals)
        )
        return sa.and_(*guards, cmp_expr)

    text_val = _normalize_text(expected)
    if text_val is None:
        return None
    if dialect_name == "sqlite" and not text_val.isascii():
        return None
    if dialect_name == "mysql" and not text_val.isascii():
        norm_expr = norm_col.collate("utf8mb4_bin")
        target: Any = sa.literal(text_val).collate("utf8mb4_bin")
    else:
        norm_expr = norm_col
        target = text_val

    if operator == "=":
        return sa.and_(*guards, norm_expr == target)
    if operator == "!=":
        return sa.and_(*guards, norm_expr != target)
    return None


def build_sql_filter_plan(
    constraints: Constraints | None,
    adapter: QueryFilterAdapter,
    *,
    dialect_name: str,
) -> SQLFilterPlan:
    """Phân tách `constraints` thành các mệnh đề SQL thực thi được và phần còn lại cho Python."""
    sql_clauses: list[ColumnElement[bool]] = []
    applied_constraints: Constraints = {}
    remaining_constraints: Constraints = {}

    for field_name, (operator, expected) in (constraints or {}).items():
        validate_constraint(adapter.domain, field_name, operator)
        kind = get_field_kind(adapter.domain, field_name)
        col = adapter.get_column(field_name)

        clause: ColumnElement[bool] | None = None
        if kind == "number" and col is not None:
            clause = _build_number_clause(col, operator, expected)
        elif kind == "text" and col is not None:
            clause = _build_text_clause(
                col, operator, expected, dialect_name=dialect_name
            )

        if clause is None:
            clause = adapter.build_custom_clause(
                field_name,
                operator,
                expected,
                dialect_name=dialect_name,
            )

        if clause is None:
            remaining_constraints[field_name] = (operator, expected)
        else:
            sql_clauses.append(clause)
            applied_constraints[field_name] = (operator, expected)

    return SQLFilterPlan(
        sql_clauses=sql_clauses,
        applied_constraints=applied_constraints,
        remaining_constraints=remaining_constraints,
    )


def build_excluded_condition(
    sql_clauses: Sequence[ColumnElement[bool]],
) -> ColumnElement[bool]:
    """Tạo mệnh đề phủ định chuẩn xác cho SQL 3-valued logic (NULL/UNKNOWN -> bị loại)."""
    combined = sa.and_(*sql_clauses)
    return sa.case((combined, sa.false()), else_=sa.true())
