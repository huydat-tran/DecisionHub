"""Unit tests cho Bước 4 - WSM Calculator (kiểm tra weight, tính tổng Σ(w × s), dữ liệu thiếu)."""

from decimal import Decimal
from pathlib import Path
import sys
import unittest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.modules.decision.engine.calculator import (
    NEUTRAL_SCORE,
    WEIGHT_PREFERENCE,
    WEIGHT_PREP_TIME,
    WEIGHT_PRICE,
    calculate_food_wsm,
    calculate_preference_score,
    calculate_wsm,
    validate_weights,
)


class TestValidateWeights(unittest.TestCase):
    """Kiểm tra validate_weights() với nhiều dạng đầu vào."""

    def test_valid_list_sums_to_one(self) -> None:
        """Tổng weight đúng bằng 1.0 → trả dict field_name: weight."""
        criteria = [
            {"name": "Giá", "weight": Decimal("0.4000")},
            {"name": "Mức phù hợp nhu cầu/khẩu vị", "weight": Decimal("0.3500")},
            {"name": "Thời gian chuẩn bị", "weight": Decimal("0.2500")},
        ]
        weights = validate_weights(criteria)
        self.assertAlmostEqual(weights["price"], 0.40)
        self.assertAlmostEqual(weights["preference"], 0.35)
        self.assertAlmostEqual(weights["prep_time"], 0.25)

    def test_valid_dict_sums_to_one(self) -> None:
        """Dict trực tiếp {field: weight} cũng được chấp nhận."""
        weights = validate_weights({"price": 0.5, "preference": 0.3, "prep_time": 0.2})
        self.assertAlmostEqual(weights["price"], 0.5)
        self.assertAlmostEqual(weights["preference"], 0.3)
        self.assertAlmostEqual(weights["prep_time"], 0.2)

    def test_total_weight_less_than_one_raises(self) -> None:
        """Tổng weight < 1.0 phải raise ValueError chứa '1.0'."""
        with self.assertRaises(ValueError) as ctx:
            validate_weights([
                {"name": "price", "weight": 0.4},
                {"name": "preference", "weight": 0.5},
            ])
        self.assertIn("1.0", str(ctx.exception))

    def test_total_weight_greater_than_one_raises(self) -> None:
        """Tổng weight > 1.0 phải raise ValueError chứa '1.0'."""
        with self.assertRaises(ValueError) as ctx:
            validate_weights({"price": 0.6, "preference": 0.5})
        self.assertIn("1.0", str(ctx.exception))

    def test_negative_weight_raises(self) -> None:
        """Weight âm phải raise ValueError chứa 'không được âm'."""
        with self.assertRaises(ValueError) as ctx:
            validate_weights([
                {"name": "price", "weight": -0.2},
                {"name": "preference", "weight": 1.2},
            ])
        self.assertIn("không được âm", str(ctx.exception))

    def test_none_weight_raises(self) -> None:
        """Weight None phải raise ValueError."""
        with self.assertRaises(ValueError):
            validate_weights([
                {"name": "price", "weight": None},
                {"name": "preference", "weight": 1.0},
            ])

    def test_bool_weight_raises(self) -> None:
        """Weight dạng bool (True) phải raise ValueError (bool không phải số hợp lệ)."""
        with self.assertRaises(ValueError):
            validate_weights([{"name": "price", "weight": True}])

    def test_invalid_string_weight_raises(self) -> None:
        """Weight chuỗi không chuyển đổi được phải raise ValueError."""
        with self.assertRaises(ValueError):
            validate_weights([
                {"name": "price", "weight": "khong_hop_le"},
                {"name": "prep_time", "weight": 1.0},
            ])

    def test_nan_weight_raises(self) -> None:
        """Weight NaN phải raise ValueError."""
        with self.assertRaises(ValueError):
            validate_weights({"price": float("nan"), "prep_time": 1.0})

    def test_empty_list_raises(self) -> None:
        """Danh sách rỗng phải raise ValueError."""
        with self.assertRaises(ValueError):
            validate_weights([])

    def test_empty_dict_raises(self) -> None:
        """Dict rỗng phải raise ValueError."""
        with self.assertRaises(ValueError):
            validate_weights({})


class TestCalculateWSM(unittest.TestCase):
    """Kiểm tra calculate_wsm() tính tổng Σ(w × s) đúng."""

    def setUp(self) -> None:
        self.criteria = [
            {"name": "Giá", "weight": 0.40},
            {"name": "Mức phù hợp nhu cầu/khẩu vị", "weight": 0.35},
            {"name": "Thời gian chuẩn bị", "weight": 0.25},
        ]

    def test_empty_candidates_returns_empty_list(self) -> None:
        """Danh sách rỗng → trả danh sách rỗng."""
        self.assertEqual(calculate_wsm([], self.criteria), [])

    def test_calculate_wsm_normal(self) -> None:
        """Tính đúng công thức Σ(w × s) và làm tròn 2 chữ số."""
        candidates = [
            {
                "id": 1,
                "name": "Món A",
                "criteria_scores": {"price": 40.0, "preference": 100.0, "prep_time": 50.0},
            },
            {
                "id": 2,
                "name": "Món B",
                "criteria_scores": {"price": 20.0, "preference": 50.0, "prep_time": 66.67},
            },
            {
                "id": 3,
                "name": "Món C",
                "criteria_scores": {"price": 60.0, "preference": 50.0, "prep_time": 33.33},
            },
        ]
        results = calculate_wsm(candidates, self.criteria)

        # Món A: 0.4*40 + 0.35*100 + 0.25*50 = 16.0 + 35.0 + 12.5 = 63.50
        self.assertEqual(results[0]["score"], 63.50)

        # Món B: 0.4*20 + 0.35*50 + 0.25*66.67 = 8.0 + 17.5 + 16.6675 ≈ 42.17
        self.assertEqual(results[1]["score"], 42.17)

        # Món C: 0.4*60 + 0.35*50 + 0.25*33.33 = 24.0 + 17.5 + 8.3325 ≈ 49.83
        self.assertEqual(results[2]["score"], 49.83)

    def test_missing_criterion_score_not_imputed(self) -> None:
        """Tiêu chí có normalized_score là None không đóng góp vào tổng."""
        candidates = [
            {
                "id": 1,
                "name": "Cơm tấm",
                "criteria_scores": {"price": 50.0, "preference": 50.0, "prep_time": None},
            }
        ]
        results = calculate_wsm(candidates, self.criteria)

        # prep_time None → không tự suy diễn
        # total = 0.40*50 + 0.35*50 = 20.0 + 17.5 = 37.50
        self.assertEqual(results[0]["score"], 37.50)
        self.assertIsNone(results[0]["criteria_scores"]["prep_time"])

    def test_does_not_mutate_input_dict(self) -> None:
        """calculate_wsm() không được sửa dict ứng viên gốc."""
        original = {
            "id": 1,
            "name": "Phở",
            "criteria_scores": {"price": 100.0, "preference": 100.0, "prep_time": 100.0},
        }
        calculate_wsm([original], self.criteria)
        self.assertNotIn("score", original)


class TestCalculateWSMRoundingConsistency(unittest.TestCase):
    """Hồi quy: tổng WSM phải đúng công thức và khớp với contribution trả về."""

    def setUp(self) -> None:
        self.criteria = [
            {"name": "Giá", "weight": 0.40},
            {"name": "Mức phù hợp nhu cầu/khẩu vị", "weight": 0.35},
            {"name": "Thời gian chuẩn bị", "weight": 0.25},
        ]

    def test_decimal_scores_use_exact_wsm_formula(self) -> None:
        """Điểm nhiều chữ số thập phân: total_score = round(Σ(w×s), 2), không lệch 0.01."""
        candidates = [
            {
                "id": 1,
                "name": "Món A",
                "criteria_scores": {
                    "price": 33.33,
                    "preference": 66.67,
                    "prep_time": 12.34,
                },
            }
        ]
        result = calculate_wsm(candidates, self.criteria)[0]

        # 0.40*33.33 + 0.35*66.67 + 0.25*12.34
        # = 13.332 + 23.3345 + 3.085 = 39.7515 -> 39.75
        expected = 0.40 * 33.33 + 0.35 * 66.67 + 0.25 * 12.34
        self.assertAlmostEqual(expected, 39.7515, places=6)
        self.assertEqual(result["total_score"], round(expected, 2))
        self.assertEqual(result["score"], result["total_score"])

    def test_total_score_equals_sum_of_returned_contributions(self) -> None:
        """SUM(criteria_details[*].contribution) phải khớp total_score."""
        candidates = [
            {
                "id": 1,
                "name": "Món A",
                "criteria_scores": {
                    "price": 33.33,
                    "preference": 66.67,
                    "prep_time": 12.34,
                },
            },
            {
                "id": 2,
                "name": "Món B",
                "criteria_scores": {
                    "price": 7.24,
                    "preference": 53.59,
                    "prep_time": 36.57,
                },
            },
        ]
        for result in calculate_wsm(candidates, self.criteria):
            details = result["criteria_details"]
            sum_details = sum(v["contribution"] for v in details.values())
            sum_contrib = sum(result["criteria_contributions"].values())

            self.assertEqual(round(sum_details, 2), result["total_score"])
            self.assertEqual(round(sum_contrib, 2), result["total_score"])
            self.assertEqual(sum_details, sum_contrib)

    def test_contribution_equals_weight_times_score(self) -> None:
        """contribution = weight * normalized_score (đúng công thức)."""
        candidates = [
            {
                "id": 1,
                "name": "Món A",
                "criteria_scores": {
                    "price": 33.33,
                    "preference": 66.67,
                    "prep_time": 12.34,
                },
            }
        ]
        details = calculate_wsm(candidates, self.criteria)[0]["criteria_details"]
        for field, info in details.items():
            expected = info["weight"] * info["normalized_score"]
            self.assertAlmostEqual(info["contribution"], expected, places=6)

    def test_missing_criterion_contributes_zero(self) -> None:
        """Tiêu chí None vẫn xuất hiện trong criteria_details với contribution = 0."""
        candidates = [
            {
                "id": 1,
                "name": "Món A",
                "criteria_scores": {"price": 40.0, "preference": 100.0, "prep_time": None},
            }
        ]
        result = calculate_wsm(candidates, self.criteria)[0]
        details = result["criteria_details"]

        self.assertIsNone(details["prep_time"]["normalized_score"])
        self.assertEqual(details["prep_time"]["contribution"], 0.0)
        # 0.40*40 + 0.35*100 = 16.0 + 35.0 = 51.00
        self.assertEqual(result["total_score"], 51.00)
        self.assertEqual(
            round(sum(v["contribution"] for v in details.values()), 2),
            result["total_score"],
        )


class TestCalculatePreferenceScore(unittest.TestCase):
    """Kiểm tra calculate_preference_score() và tích hợp với calculate_food_wsm()."""

    def test_01_cay_va_chua_both_match_returns_100(self) -> None:
        """1. Chọn Cay và Chua, món có cả hai → 100 điểm."""
        self.assertEqual(
            calculate_preference_score(["Cay", "Chua"], ["Cay", "Chua"]),
            100.0,
        )

    def test_02_cay_va_chua_only_cay_returns_50(self) -> None:
        """2. Chọn Cay và Chua, món chỉ có Cay → 50 điểm."""
        self.assertEqual(
            calculate_preference_score(["Cay"], ["Cay", "Chua"]),
            50.0,
        )

    def test_03_cay_va_chua_only_chua_returns_50(self) -> None:
        """3. Chọn Cay và Chua, món chỉ có Chua → 50 điểm."""
        self.assertEqual(
            calculate_preference_score(["Chua"], ["Cay", "Chua"]),
            50.0,
        )

    def test_04_cay_va_chua_no_match_or_no_tags_returns_0(self) -> None:
        """4. Chọn Cay và Chua, món không có khẩu vị trùng khớp hoặc không có tag → 0 điểm."""
        self.assertEqual(calculate_preference_score(["Mặn"], ["Cay", "Chua"]), 0.0)
        self.assertEqual(calculate_preference_score([], ["Cay", "Chua"]), 0.0)
        self.assertEqual(calculate_preference_score(None, ["Cay", "Chua"]), 0.0)

    def test_05_three_preferences_two_matched_returns_66_67(self) -> None:
        """5. Chọn 3 khẩu vị, món khớp 2 → 66.67 điểm."""
        score = calculate_preference_score(["Cay", "Chua"], ["Cay", "Chua", "Ngọt"])
        self.assertAlmostEqual(score, 66.67, places=2)
        self.assertEqual(round(score, 2), 66.67)

    def test_06_none_preferences_returns_neutral_50(self) -> None:
        """6. Không chọn khẩu vị (None) → 50 điểm (NEUTRAL_SCORE)."""
        self.assertEqual(calculate_preference_score(["Cay", "Chua"], None), NEUTRAL_SCORE)
        self.assertEqual(calculate_preference_score(None, None), NEUTRAL_SCORE)

    def test_07_empty_preferences_returns_neutral_50(self) -> None:
        """7. Không chọn khẩu vị (danh sách rỗng) → 50 điểm (NEUTRAL_SCORE)."""
        self.assertEqual(calculate_preference_score(["Cay", "Chua"], []), NEUTRAL_SCORE)
        self.assertEqual(
            calculate_preference_score(["Cay", "Chua"], ["", "   "]),
            NEUTRAL_SCORE,
        )

    def test_08_case_insensitive_matching(self) -> None:
        """8. Khẩu vị viết hoa/thường khác nhau → vẫn khớp."""
        self.assertEqual(
            calculate_preference_score(["cAy", "CHUA"], ["Cay", "chua"]),
            100.0,
        )

    def test_09_whitespace_trimmed_when_matching(self) -> None:
        """9. Khẩu vị có khoảng trắng thừa → vẫn khớp."""
        self.assertEqual(
            calculate_preference_score(
                ["  Cay  ", "\tChua\n", "Ít   dầu"],
                ["cay", "  chua ", " ít dầu "],
            ),
            100.0,
        )

    def test_10_duplicate_preferences_and_tags_not_double_counted(self) -> None:
        """10. Danh sách khẩu vị có phần tử trùng lặp → không tính trùng."""
        # Người dùng chọn ["Cay", "cay", "Chua"] → thực chất chỉ có 2 khẩu vị: cay, chua.
        self.assertEqual(
            calculate_preference_score(["Cay", "CAY"], ["Cay", "cay", "Chua"]),
            50.0,
        )
        self.assertEqual(
            calculate_preference_score(["Cay", "Chua", "chua"], ["Cay", "cay", "Chua"]),
            100.0,
        )

    def test_score_always_between_0_and_100_and_food_wsm_integration(self) -> None:
        """Đảm bảo điểm nằm trong [0, 100] và giữ nguyên trọng số WSM Food mặc định."""
        for tags in (None, [], ["Cay"], ["Cay", "Chua"], ["Mặn"]):
            for prefs in (None, [], ["Cay"], ["Cay", "Chua", "Ngọt"]):
                score = calculate_preference_score(tags, prefs)
                self.assertGreaterEqual(score, 0.0)
                self.assertLessEqual(score, 100.0)

        self.assertEqual(WEIGHT_PRICE, 0.40)
        self.assertEqual(WEIGHT_PREFERENCE, 0.35)
        self.assertEqual(WEIGHT_PREP_TIME, 0.25)

        result = calculate_food_wsm(
            price=30_000,
            prep_time=15,
            food_tags=["Cay"],
            budget_max=50_000,
            max_prep_time=30,
            preferred_tags=["Cay", "Chua"],
        )
        # price=40.0 (0.4 -> 16.0), preference=50.0 (0.35 -> 17.5), prep_time=50.0 (0.25 -> 12.5)
        self.assertAlmostEqual(result.criteria_scores.preference, 50.0)
        self.assertAlmostEqual(result.score, 46.0)


if __name__ == "__main__":
    unittest.main()
