"""Unit tests cho Bước 3 - Criteria Scoring (chuẩn hóa benefit/cost, min=max, dữ liệu thiếu)."""

import sys
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

# Đảm bảo import được `app.*` khi chạy từ root repo hoặc từ `backend/`
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.modules.decision.engine.scoring import (
    EQUAL_RANGE_SCORE,
    normalize_benefit,
    normalize_cost,
    normalize_value,
    score_candidates,
    score_criterion,
)


class TestNormalization(unittest.TestCase):
    def test_normalize_benefit_range(self) -> None:
        self.assertEqual(normalize_benefit(0, 0, 100), 0.0)
        self.assertEqual(normalize_benefit(50, 0, 100), 50.0)
        self.assertEqual(normalize_benefit(100, 0, 100), 100.0)
        self.assertAlmostEqual(normalize_benefit(3, 1, 5), 50.0)

    def test_normalize_cost_range(self) -> None:
        self.assertEqual(normalize_cost(10_000, 10_000, 50_000), 100.0)
        self.assertAlmostEqual(normalize_cost(30_000, 10_000, 50_000), 100.0 * (10_000 / 30_000))
        self.assertEqual(normalize_cost(50_000, 10_000, 50_000), 20.0)

    def test_normalize_cost_zero_fallback(self) -> None:
        # Khi min_val <= 0 hoặc value <= 0, fallback về Min-Max để tránh chia 0
        self.assertEqual(normalize_cost(0, 0, 50_000), 100.0)
        self.assertEqual(normalize_cost(25_000, 0, 50_000), 50.0)
        self.assertEqual(normalize_cost(50_000, 0, 50_000), 0.0)

    def test_min_equals_max_returns_equal_range_score(self) -> None:
        self.assertEqual(normalize_benefit(42, 42, 42), EQUAL_RANGE_SCORE)
        self.assertEqual(normalize_cost(42, 42, 42), EQUAL_RANGE_SCORE)

    def test_normalize_value_missing_returns_none(self) -> None:
        self.assertIsNone(normalize_value(None, 0, 100, "benefit"))
        self.assertIsNone(normalize_value(True, 0, 100, "cost"))
        self.assertIsNone(normalize_value(float("nan"), 0, 100, "min"))
        self.assertIsNone(normalize_value(float("inf"), 0, 100, "max"))
        self.assertIsNone(normalize_value(float("-inf"), 0, 100, "cost"))
        self.assertIsNone(normalize_value("", 0, 100, "benefit"))
        self.assertIsNone(normalize_value("abc", 0, 100, "cost"))

    def test_normalize_value_numeric_string_and_decimal(self) -> None:
        self.assertEqual(normalize_value(" 50 ", 0, 100, "benefit"), 50.0)
        self.assertAlmostEqual(
            normalize_value(Decimal(30000), 10_000, 50_000, "cost"),
            100.0 * (10_000 / 30_000),
        )

    def test_invalid_direction_or_bounds_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_value(10, 0, 100, "unknown")
        with self.assertRaises(ValueError):
            normalize_benefit(10, 100, 0)
        with self.assertRaises(ValueError):
            normalize_cost(10, 100, 0)


class TestScoreCriterion(unittest.TestCase):
    def test_score_criterion_handles_missing_without_imputing(self) -> None:
        # min=10, max=30 (None không tham gia min/max và giữ nguyên None)
        scores = score_criterion([10, None, 30, 20], "cost")
        self.assertEqual(scores[0], 100.0)
        self.assertIsNone(scores[1])
        self.assertAlmostEqual(scores[2], 100.0 * (10 / 30))
        self.assertEqual(scores[3], 50.0)

    def test_score_criterion_all_equal_with_missing(self) -> None:
        scores = score_criterion([25_000, None, 25_000], "min")
        self.assertEqual(scores, [EQUAL_RANGE_SCORE, None, EQUAL_RANGE_SCORE])

    def test_score_criterion_all_missing(self) -> None:
        scores = score_criterion([None, None], "benefit")
        self.assertEqual(scores, [None, None])


class TestScoreCandidatesFood(unittest.TestCase):
    def setUp(self) -> None:
        self.food_criteria = [
            {
                "domain": "food",
                "name": "Giá",
                "direction": "min",
                "weight": Decimal("0.4000"),
            },
            {
                "domain": "food",
                "name": "Mức phù hợp nhu cầu/khẩu vị",
                "direction": "max",
                "weight": Decimal("0.3500"),
            },
            {
                "domain": "food",
                "name": "Thời gian chuẩn bị",
                "direction": "min",
                "weight": Decimal("0.2500"),
            },
        ]

    def test_empty_candidates(self) -> None:
        self.assertEqual(score_candidates([], self.food_criteria), [])

    def test_food_criteria_scoring_benefit_cost_and_missing(self) -> None:
        candidates = [
            {
                "id": 1,
                "name": "Phở bò",
                "price": 40_000,
                "preference": 80,
                "prep_time": 10,
            },
            {
                "id": 2,
                "name": "Bún chả",
                "price": 60_000,
                "preference": 40,
                "prep_time": 20,
            },
            {
                "id": 3,
                "name": "Cơm tấm",
                "price": 50_000,
                "preference": 60,
                "prep_time": None,
            },
        ]
        scored = score_candidates(candidates, self.food_criteria)

        # score_candidates() chỉ chuẩn hóa, không tính tổng WSM
        self.assertNotIn("score", scored[0])

        # Món 1: price=100, preference=100, prep_time=100
        self.assertEqual(
            scored[0]["criteria_scores"],
            {"price": 100.0, "preference": 100.0, "prep_time": 100.0},
        )

        # Món 2: price=40/60*100=66.67, preference=0, prep_time=10/20*100=50
        self.assertEqual(
            scored[1]["criteria_scores"],
            {"price": 66.67, "preference": 0.0, "prep_time": 50.0},
        )

        # Món 3: price=40/50*100=80, preference=50, prep_time=None (không tự suy diễn)
        self.assertEqual(
            scored[2]["criteria_scores"],
            {"price": 80.0, "preference": 50.0, "prep_time": None},
        )

        # Không mutate dict gốc
        self.assertNotIn("criteria_scores", candidates[2])

    def test_single_candidate_min_equals_max(self) -> None:
        candidates = [
            {
                "id": 1,
                "name": "Bánh mì",
                "price": 25_000,
                "preference": 100,
                "prep_time": 5,
            }
        ]
        scored = score_candidates(candidates, self.food_criteria)
        self.assertEqual(
            scored[0]["criteria_scores"],
            {
                "price": EQUAL_RANGE_SCORE,
                "preference": EQUAL_RANGE_SCORE,
                "prep_time": EQUAL_RANGE_SCORE,
            },
        )
        # Không có trường score — tính score là việc của calculator
        self.assertNotIn("score", scored[0])

    def test_multiple_candidates_min_equals_max(self) -> None:
        candidates = [
            {
                "id": 1,
                "name": "Món A",
                "price": 40_000,
                "preference": 80,
                "prep_time": 15,
            },
            {
                "id": 2,
                "name": "Món B",
                "price": 40_000,
                "preference": 80,
                "prep_time": 15,
            },
        ]
        scored = score_candidates(candidates, self.food_criteria)
        for item in scored:
            self.assertEqual(
                item["criteria_scores"],
                {
                    "price": EQUAL_RANGE_SCORE,
                    "preference": EQUAL_RANGE_SCORE,
                    "prep_time": EQUAL_RANGE_SCORE,
                },
            )
            # score_candidates() chỉ chuẩn hóa, không tính score
            self.assertNotIn("score", item)

    def test_all_candidates_missing_one_criterion(self) -> None:
        candidates = [
            {"id": 1, "price": 30_000, "preference": 80, "prep_time": None},
            {"id": 2, "price": 50_000, "preference": 40, "prep_time": None},
        ]
        scored = score_candidates(candidates, self.food_criteria)
        self.assertEqual(
            scored[0]["criteria_scores"],
            {"price": 100.0, "preference": 100.0, "prep_time": None},
        )
        self.assertNotIn("score", scored[0])
        self.assertEqual(
            scored[1]["criteria_scores"],
            {"price": 60.0, "preference": 0.0, "prep_time": None},
        )
        self.assertNotIn("score", scored[1])

    def test_invalid_weight_raises_value_error(self) -> None:
        bad_criteria = [
            {"domain": "food", "name": "Giá", "direction": "min", "weight": -0.5}
        ]
        with self.assertRaises(ValueError):
            score_candidates([{"id": 1, "price": 20_000}], bad_criteria)

    def test_travel_criteria_mapping_and_object_candidate(self) -> None:
        travel_criteria = [
            {"domain": "travel", "name": "cost", "direction": "min", "weight": 0.4},
            {"domain": "travel", "name": "duration", "direction": "min", "weight": 0.3},
            {
                "domain": "travel",
                "name": "activities",
                "direction": "max",
                "weight": 0.3,
            },
        ]
        candidates = [
            SimpleNamespace(
                id=1, estimated_cost=300_000, estimated_duration=4.0, activities=90
            ),
            SimpleNamespace(
                id=2, estimated_cost=700_000, estimated_duration=8.0, activities=50
            ),
        ]
        scored = score_candidates(candidates, travel_criteria)
        self.assertEqual(
            scored[0]["criteria_scores"],
            {"estimated_cost": 100.0, "estimated_duration": 100.0, "activities": 100.0},
        )
        self.assertNotIn("score", scored[0])
        self.assertEqual(
            scored[1]["criteria_scores"],
            {"estimated_cost": 42.86, "estimated_duration": 50.0, "activities": 0.0},
        )
        self.assertNotIn("score", scored[1])


from app.modules.decision.engine.pipeline import evaluate_decision
from app.modules.decision.models import DecisionCriterion
from app.modules.decision.engine.query_filter.adapters.travel_adapter import (
    adapt_travel_candidates,
    adapt_travel_criteria,
)
from app.modules.travel.models import TravelPlace, TravelRegion


class TestTravelAdapterNormalization(unittest.TestCase):
    """Kiểm thử Criteria Scoring & Normalization sau khi ghép Travel Adapter."""

    def test_adapted_travel_places_cost_duration_activities_normalization(self) -> None:
        """TC-SCR-01/02/03/06: Chuẩn hóa cost(min), duration(min), activities(max) và không mutate input."""
        places = [
            TravelPlace(
                id=1,
                name="Điểm A",
                province_city="Hà Nội",
                region=TravelRegion.BAC,
                estimated_cost=200_000,
                estimated_duration=Decimal("2.0"),
                activity_type="Văn hóa lịch sử",
                highlights="H1",
                is_active=True,
            ),
            TravelPlace(
                id=2,
                name="Điểm B",
                province_city="Đà Nẵng",
                region=TravelRegion.TRUNG,
                estimated_cost=600_000,
                estimated_duration=Decimal("4.0"),
                activity_type="Nghỉ dưỡng biển",
                highlights="H1, H2, H3",
                is_active=True,
            ),
            TravelPlace(
                id=3,
                name="Điểm C",
                province_city="Kiên Giang",
                region=TravelRegion.TAY_NAM_BO,
                estimated_cost=1_000_000,
                estimated_duration=Decimal("6.0"),
                activity_type="Khám phá thiên nhiên",
                highlights="H1, H2, H3, H4, H5",
                is_active=True,
            ),
        ]

        adapted = adapt_travel_candidates(places)
        criteria = adapt_travel_criteria()
        scored = score_candidates(adapted, criteria)

        self.assertEqual(
            scored[0]["criteria_scores"],
            {"estimated_cost": 100.0, "estimated_duration": 100.0, "activities": 0.0},
        )
        self.assertEqual(
            scored[1]["criteria_scores"],
            {"estimated_cost": 33.33, "estimated_duration": 50.0, "activities": 50.0},
        )
        self.assertEqual(
            scored[2]["criteria_scores"],
            {"estimated_cost": 20.0, "estimated_duration": 33.33, "activities": 100.0},
        )
        for item in scored:
            self.assertNotIn("score", item)
        self.assertNotIn("criteria_scores", adapted[0])

    def test_adapted_travel_min_equals_max_and_single_candidate(self) -> None:
        """TC-SCR-04 & TC-EDG-03: Khi min == max (nhiều hoặc 1 ứng viên), trả về EQUAL_RANGE_SCORE (100.0)."""
        places = [
            TravelPlace(
                id=1,
                name="Điểm Đồng Giá 1",
                province_city="Ninh Bình",
                region=TravelRegion.BAC,
                estimated_cost=500_000,
                estimated_duration=Decimal("4.0"),
                activity_type="Khám phá thiên nhiên",
                highlights="H1, H2",
                is_active=True,
            ),
            TravelPlace(
                id=2,
                name="Điểm Đồng Giá 2",
                province_city="Quảng Ninh",
                region=TravelRegion.BAC,
                estimated_cost=500_000,
                estimated_duration=Decimal("4.0"),
                activity_type="Khám phá thiên nhiên",
                highlights="H3, H4",
                is_active=True,
            ),
        ]
        criteria = adapt_travel_criteria()

        adapted_pair = adapt_travel_candidates(places)
        scored_pair = score_candidates(adapted_pair, criteria)
        for item in scored_pair:
            self.assertEqual(
                item["criteria_scores"],
                {
                    "estimated_cost": EQUAL_RANGE_SCORE,
                    "estimated_duration": EQUAL_RANGE_SCORE,
                    "activities": EQUAL_RANGE_SCORE,
                },
            )

        adapted_single = adapt_travel_candidates([places[0]])
        scored_single = score_candidates(adapted_single, criteria)
        self.assertEqual(
            scored_single[0]["criteria_scores"],
            {
                "estimated_cost": EQUAL_RANGE_SCORE,
                "estimated_duration": EQUAL_RANGE_SCORE,
                "activities": EQUAL_RANGE_SCORE,
            },
        )

    def test_adapted_travel_zero_cost_and_decimal_duration(self) -> None:
        """TC-EDG-04 & TC-EDG-05: Chi phí 0đ và thời lượng Decimal thập phân chuẩn hóa chính xác."""
        places = [
            TravelPlace(
                id=1,
                name="Công viên miễn phí",
                province_city="TP.HCM",
                region=TravelRegion.NAM,
                estimated_cost=0,
                estimated_duration=Decimal("1.5"),
                activity_type="Văn hóa lịch sử",
                highlights="H1, H2",
                is_active=True,
            ),
            TravelPlace(
                id=2,
                name="Khu du lịch có vé",
                province_city="Lâm Đồng",
                region=TravelRegion.TAY_NGUYEN,
                estimated_cost=500_000,
                estimated_duration=Decimal("4.5"),
                activity_type="Khám phá thiên nhiên",
                highlights="H1",
                is_active=True,
            ),
        ]
        adapted = adapt_travel_candidates(places)
        criteria = adapt_travel_criteria()
        scored = score_candidates(adapted, criteria)

        self.assertEqual(
            scored[0]["criteria_scores"],
            {"estimated_cost": 100.0, "estimated_duration": 100.0, "activities": 100.0},
        )
        self.assertEqual(
            scored[1]["criteria_scores"],
            {"estimated_cost": 0.0, "estimated_duration": 33.33, "activities": 0.0},
        )

    def test_adapted_travel_missing_highlights_and_none_criterion_value(self) -> None:
        """TC-MAP-02 & TC-SCR-05: highlights thiếu -> 0.0; nếu dict có None thì không tự suy diễn."""
        places = [
            TravelPlace(
                id=1,
                name="Thiếu highlights None",
                province_city="Huế",
                region=TravelRegion.TRUNG,
                estimated_cost=300_000,
                estimated_duration=Decimal("3.0"),
                activity_type="Văn hóa lịch sử",
                highlights=None,
                is_active=True,
            ),
            TravelPlace(
                id=2,
                name="Thiếu highlights rỗng",
                province_city="Huế",
                region=TravelRegion.TRUNG,
                estimated_cost=600_000,
                estimated_duration=Decimal("5.0"),
                activity_type="Văn hóa lịch sử",
                highlights="",
                is_active=True,
            ),
        ]
        adapted = adapt_travel_candidates(places)
        self.assertEqual(adapted[0]["activities"], 0.0)
        self.assertEqual(adapted[1]["activities"], 0.0)

        # Nếu dict ứng viên sau adapt bị thiếu (None) giá trị tiêu chí -> giữ None trong criteria_scores
        adapted_with_none = [dict(adapted[0], activities=None), dict(adapted[1])]
        criteria = adapt_travel_criteria()
        scored = score_candidates(adapted_with_none, criteria)
        self.assertIsNone(scored[0]["criteria_scores"]["activities"])
        self.assertEqual(scored[1]["criteria_scores"]["activities"], EQUAL_RANGE_SCORE)

    def test_adapted_travel_db_criteria_and_custom_weights_pipeline(self) -> None:
        """DecisionCriterion ORM (domain='travel') + custom_weights qua adapter -> WSM & ranking đúng."""
        db_criteria = [
            DecisionCriterion(
                domain="travel",
                name="cost",
                direction="min",
                weight=Decimal("0.4000"),
            ),
            DecisionCriterion(
                domain="travel",
                name="duration",
                direction="min",
                weight=Decimal("0.3000"),
            ),
            DecisionCriterion(
                domain="travel",
                name="activities",
                direction="max",
                weight=Decimal("0.3000"),
            ),
        ]
        places = [
            TravelPlace(
                id=1,
                name="Địa điểm tiết kiệm",
                province_city="Ninh Bình",
                region=TravelRegion.BAC,
                estimated_cost=200_000,
                estimated_duration=Decimal("6.0"),
                activity_type="Khám phá thiên nhiên",
                highlights="H1",
                is_active=True,
            ),
            TravelPlace(
                id=2,
                name="Địa điểm đắt hơn nhưng nhanh",
                province_city="Quảng Ninh",
                region=TravelRegion.BAC,
                estimated_cost=800_000,
                estimated_duration=Decimal("2.0"),
                activity_type="Nghỉ dưỡng biển",
                highlights="H1, H2, H3",
                is_active=True,
            ),
        ]

        adapted_candidates = adapt_travel_candidates(places)
        adapted_criteria = adapt_travel_criteria(
            db_criteria,
            custom_weights={"cost": 0.6, "duration": 0.2, "activities": 0.2},
        )
        result = evaluate_decision(
            candidates=adapted_candidates,
            criteria=adapted_criteria,
            domain="travel",
        )

        self.assertTrue(result["has_valid_candidates"])
        ranked = result["valid_candidates"]
        # Điểm 1: cost=100*0.6 + duration=33.33*0.2 + activities=0*0.2 = 66.67
        # Điểm 2: cost=25*0.6 + duration=100*0.2 + activities=100*0.2 = 55.0
        self.assertEqual(ranked[0]["id"], 1)
        self.assertEqual(ranked[0]["score"], 66.67)
        self.assertEqual(ranked[1]["id"], 2)
        self.assertEqual(ranked[1]["score"], 55.0)


if __name__ == "__main__":
    unittest.main()
