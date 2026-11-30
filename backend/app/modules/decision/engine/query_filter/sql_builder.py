"""Chuyển đổi các điều kiện Hard Constraints thành biểu thức SQLAlchemy.

Module này cung cấp các helper chung để xây dựng biểu thức WHERE cho các
field dạng số, text và điều phối việc chuyển đổi toàn bộ Constraints
thông qua Adapter của domain tương ứng.
"""

from decimal import Decimal
from typing import Any

import sqlalchemy as sa
from sqlalchemy import func
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.modules.decision.engine.filters import _as_list, _normalize_text, _to_number
from app.modules.decision.engine.query_filter.base import BaseQueryAdapter


def get_session_dialect_name(db: Session) -> str:
    """Trả về tên dialect SQLAlchemy viết thường (mysql, sqlite, ...), hoặc '' nếu là mock."""
    bind = getattr(db, "bind", None)
    if bind is None and hasattr(db, "get_bind"):
        try:
            bind = db.get_bind()
        except Exception:
            bind = None
    dialect = getattr(bind, "dialect", None)
    raw_name = getattr(dialect, "name", None)
    return raw_name.lower() if isinstance(raw_name, str) else ""


def build_numeric_clause(
    column: Any,
    operator: str,
    expected: Any,
    *,
    allow_negative: bool = False,
) -> ColumnElement[bool] | None:
    """Xây dựng biểu thức so sánh cho field dạng số (price, prep_time, duration, cost, ...).

    Trả về None nếu giá trị không hợp lệ để Python xử lý ở bộ nhớ.
    """
    guards: list[ColumnElement[bool]] = [column.is_not(None)]
    if not allow_negative:
        guards.append(column >= 0)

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
        cmp_expr = column.in_(nums) if operator == "in" else column.not_in(nums)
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
        return sa.and_(*guards, column <= bound)
    if operator == ">=":
        return sa.and_(*guards, column >= bound)
    if operator == "=":
        return sa.and_(*guards, column == bound)
    if operator == "!=":
        return sa.and_(*guards, column != bound)
    return None


def build_text_clause(
    column: Any,
    operator: str,
    expected: Any,
    *,
    dialect_name: str,
) -> ColumnElement[bool] | None:
    """Xây dựng biểu thức so sánh cho field dạng text (meal_type, region, ...).

    Tự động chuẩn hóa chữ thường (lower + trim) và xử lý collation phù hợp.
    """
    norm_col = func.lower(func.trim(column))
    guards: list[ColumnElement[bool]] = [column.is_not(None), func.trim(column) != ""]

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


def build_sql_constraints(
    adapter: BaseQueryAdapter,
    constraints: dict[str, tuple[str, Any]] | None,
    *,
    dialect_name: str,
) -> tuple[list[ColumnElement[bool]], dict[str, tuple[str, Any]]]:
    """Chuyển đổi tập constraints thành biểu thức SQL WHERE qua adapter.

    Returns:
        tuple[sql_clauses, remaining_constraints]:
        - sql_clauses: Danh sách các ColumnElement[bool] có thể lọc an toàn tại SQL.
        - remaining_constraints: Các điều kiện chưa được lọc bằng SQL (phải lọc bằng Python).
    """
    sql_clauses: list[ColumnElement[bool]] = []
    remaining_constraints: dict[str, tuple[str, Any]] = {}

    for field_name, (operator, expected) in (constraints or {}).items():
        clause = adapter.build_field_clause(
            field_name,
            operator,
            expected,
            dialect_name=dialect_name,
        )
        if clause is None:
            remaining_constraints[field_name] = (operator, expected)
        else:
            sql_clauses.append(clause)

    return sql_clauses, remaining_constraints


def build_exclusion_condition(
    combined_sql: ColumnElement[bool],
) -> ColumnElement[bool]:
    """Xây dựng điều kiện phủ định cho phương án bị loại ở SQL (xử lý 3-valued logic)."""
    return sa.case((combined_sql, sa.false()), else_=sa.true())
