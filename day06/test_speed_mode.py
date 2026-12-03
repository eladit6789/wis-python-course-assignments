"""Tests for speed mode functionality."""

import unittest
from speed_mode import (
    SpeedModeResult,
    calculate_speed_score,
    get_difficulty_description,
    validate_difficulty,
    format_time_display,
    get_time_remaining,
    DIFFICULTY_LEVELS,
)


class TestSpeedModeCalculations(unittest.TestCase):
    """Test speed mode score calculations."""

    def test_calculate_speed_score_easy_perfect(self):
        """Perfect score on easy difficulty."""
        score = calculate_speed_score(
            correct_answers=5,
            total_questions=5,
            difficulty="easy",
            total_time_used=50.0,  # Well under 150s limit
        )
        # Base: 100 * 1.0 = 100, plus bonus for speed
        self.assertGreater(score, 100)

    def test_calculate_speed_score_medium_perfect(self):
        """Perfect score on medium difficulty gets multiplier."""
        score = calculate_speed_score(
            correct_answers=5,
            total_questions=5,
            difficulty="medium",
            total_time_used=30.0,
        )
        # Base: 100 * 1.5 = 150, plus bonus for speed
        self.assertGreater(score, 150)

    def test_calculate_speed_score_hard_perfect(self):
        """Perfect score on hard difficulty gets highest multiplier."""
        score = calculate_speed_score(
            correct_answers=5,
            total_questions=5,
            difficulty="hard",
            total_time_used=25.0,
        )
        # Base: 100 * 2.0 = 200, plus bonus for speed
        self.assertGreater(score, 200)

    def test_calculate_speed_score_partial_correct(self):
        """Partial correct answers reduce score."""
        score_perfect = calculate_speed_score(
            correct_answers=5,
            total_questions=5,
            difficulty="medium",
            total_time_used=50.0,
        )
        score_partial = calculate_speed_score(
            correct_answers=3,
            total_questions=5,
            difficulty="medium",
            total_time_used=30.0,
        )
        self.assertGreater(score_perfect, score_partial)

    def test_calculate_speed_score_no_time_bonus(self):
        """No time bonus when time limit exceeded."""
        score = calculate_speed_score(
            correct_answers=5,
            total_questions=5,
            difficulty="easy",
            total_time_used=200.0,  # Over 150s limit
        )
        # Base: 100 * 1.0 = 100, no bonus
        self.assertEqual(score, 100)

    def test_calculate_speed_score_invalid_difficulty(self):
        """Invalid difficulty returns 0."""
        score = calculate_speed_score(
            correct_answers=5,
            total_questions=5,
            difficulty="impossible",
            total_time_used=50.0,
        )
        self.assertEqual(score, 0)

    def test_calculate_speed_score_no_questions(self):
        """No questions returns 0 score."""
        score = calculate_speed_score(
            correct_answers=0,
            total_questions=0,
            difficulty="medium",
            total_time_used=0.0,
        )
        self.assertEqual(score, 0)


class TestSpeedModeResult(unittest.TestCase):
    """Test SpeedModeResult dataclass."""

    def test_accuracy_percent(self):
        """Accuracy percentage calculated correctly."""
        result = SpeedModeResult(
            correct_answers=3,
            total_questions=5,
            difficulty="medium",
            total_time_used=45.0,
            score=100,
            answers=[],
        )
        self.assertEqual(result.accuracy_percent, 60)

    def test_average_time_per_question(self):
        """Average time per question calculated correctly."""
        result = SpeedModeResult(
            correct_answers=5,
            total_questions=5,
            difficulty="medium",
            total_time_used=50.0,
            score=150,
            answers=[],
        )
        self.assertEqual(result.average_time_per_question, 10.0)

    def test_accuracy_zero_questions(self):
        """Accuracy with zero questions returns 0."""
        result = SpeedModeResult(
            correct_answers=0,
            total_questions=0,
            difficulty="easy",
            total_time_used=0.0,
            score=0,
            answers=[],
        )
        self.assertEqual(result.accuracy_percent, 0)


class TestDifficultyLevels(unittest.TestCase):
    """Test difficulty level functions."""

    def test_get_difficulty_description_easy(self):
        """Get description for easy difficulty."""
        desc = get_difficulty_description("easy")
        self.assertEqual(desc["time_per_question"], 30)
        self.assertEqual(desc["score_multiplier"], 1.0)

    def test_get_difficulty_description_medium(self):
        """Get description for medium difficulty."""
        desc = get_difficulty_description("medium")
        self.assertEqual(desc["time_per_question"], 15)
        self.assertEqual(desc["score_multiplier"], 1.5)

    def test_get_difficulty_description_hard(self):
        """Get description for hard difficulty."""
        desc = get_difficulty_description("hard")
        self.assertEqual(desc["time_per_question"], 10)
        self.assertEqual(desc["score_multiplier"], 2.0)

    def test_get_difficulty_description_invalid(self):
        """Invalid difficulty returns empty dict."""
        desc = get_difficulty_description("impossible")
        self.assertEqual(desc, {})

    def test_validate_difficulty_valid(self):
        """Valid difficulties pass validation."""
        for difficulty in ["easy", "medium", "hard"]:
            self.assertTrue(validate_difficulty(difficulty))

    def test_validate_difficulty_invalid(self):
        """Invalid difficulties fail validation."""
        self.assertFalse(validate_difficulty("impossible"))
        self.assertFalse(validate_difficulty(""))


class TestTimeFormatting(unittest.TestCase):
    """Test time formatting functions."""

    def test_format_time_display(self):
        """Format time for display."""
        self.assertEqual(format_time_display(12.345), "12.3s")
        self.assertEqual(format_time_display(5.0), "5.0s")
        self.assertEqual(format_time_display(0.5), "0.5s")

    def test_get_time_remaining_with_time_left(self):
        """Get time remaining when time left."""
        import time
        start = time.time()
        time.sleep(0.1)
        remaining = get_time_remaining(start, 10.0)
        self.assertLess(remaining, 10.0)
        self.assertGreater(remaining, 9.0)

    def test_get_time_remaining_expired(self):
        """Get time remaining when time expired returns 0."""
        import time
        start = time.time() - 10.0
        remaining = get_time_remaining(start, 5.0)
        self.assertEqual(remaining, 0)


class TestDifficultyLevelsConstants(unittest.TestCase):
    """Test difficulty levels constants."""

    def test_all_difficulties_defined(self):
        """All expected difficulties are defined."""
        expected = {"easy", "medium", "hard"}
        self.assertEqual(set(DIFFICULTY_LEVELS.keys()), expected)

    def test_difficulty_structure(self):
        """Each difficulty has required fields."""
        for difficulty, config in DIFFICULTY_LEVELS.items():
            self.assertIn("time_per_question", config)
            self.assertIn("score_multiplier", config)
            self.assertIsInstance(config["time_per_question"], int)
            self.assertIsInstance(config["score_multiplier"], (int, float))


if __name__ == "__main__":
    unittest.main()
