"""Package query_filter cho Decision Engine.

Điều phối việc lọc dữ liệu ở tầng cơ sở dữ liệu thông qua các adapter và sql_builder.
"""

from app.modules.decision.engine.query_filter.adapters.food_adapter import (
    FoodQueryAdapter,
    food_query_adapter,
)
from app.modules.decision.engine.query_filter.base import (
    BaseQueryAdapter,
    get_adapter,
    register_adapter,
)
from app.modules.decision.engine.query_filter.sql_builder import (
    build_exclusion_condition,
    build_numeric_clause,
    build_sql_constraints,
    build_text_clause,
    get_session_dialect_name,
)

__all__ = [
    "BaseQueryAdapter",
    "FoodQueryAdapter",
    "build_exclusion_condition",
    "build_numeric_clause",
    "build_sql_constraints",
    "build_text_clause",
    "food_query_adapter",
    "get_adapter",
    "get_session_dialect_name",
    "register_adapter",
]
