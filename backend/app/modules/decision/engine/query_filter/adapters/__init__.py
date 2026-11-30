"""Query filter adapters package."""

from app.modules.decision.engine.query_filter.adapters.food_adapter import (
    FoodQueryAdapter,
    food_query_adapter,
)

__all__ = ["FoodQueryAdapter", "food_query_adapter"]
