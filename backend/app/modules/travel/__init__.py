"""Module Travel: Địa điểm du lịch và gợi ý thông minh."""

from app.modules.decision.engine.query_filter.adapters.travel_adapter import (
    DEFAULT_TRAVEL_CRITERIA,
    DEFAULT_TRAVEL_WEIGHTS,
    adapt_travel_candidate,
    adapt_travel_candidates,
    adapt_travel_criteria,
)
from app.modules.travel.models import Destination, TravelPlace, TravelRegion
from app.modules.travel.schemas import (
    RecommendedTravelResponse,
    TravelAppliedFilters,
    TravelDecisionData,
    TravelPlaceCreateRequest,
    TravelPlaceDeleteData,
    TravelPlaceDeleteResponse,
    TravelPlaceDetailResponse,
    TravelPlaceListData,
    TravelPlaceListResponse,
    TravelPlaceOut,
    TravelPlaceUpdateRequest,
    TravelRecommendRequest,
    TravelRecommendResponse,
    TravelScoringResponse,
)

__all__ = [
    "DEFAULT_TRAVEL_CRITERIA",
    "DEFAULT_TRAVEL_WEIGHTS",
    "Destination",
    "RecommendedTravelResponse",
    "TravelAppliedFilters",
    "TravelDecisionData",
    "TravelPlace",
    "TravelPlaceCreateRequest",
    "TravelPlaceDeleteData",
    "TravelPlaceDeleteResponse",
    "TravelPlaceDetailResponse",
    "TravelPlaceListData",
    "TravelPlaceListResponse",
    "TravelPlaceOut",
    "TravelPlaceUpdateRequest",
    "TravelRecommendRequest",
    "TravelRecommendResponse",
    "TravelRegion",
    "TravelScoringResponse",
    "adapt_travel_candidate",
    "adapt_travel_candidates",
    "adapt_travel_criteria",
]
