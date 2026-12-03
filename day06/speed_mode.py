"""Speed mode game logic with time-based scoring and difficulty levels."""

import time
from dataclasses import dataclass
from typing import Optional


DIFFICULTY_LEVELS = {
    "easy": {"time_per_question": 30, "score_multiplier": 1.0},
    "medium": {"time_per_question": 15, "score_multiplier": 1.5},
    "hard": {"time_per_question": 10, "score_multiplier": 2.0},
}


@dataclass
class SpeedModeResult:
    """Result of a speed mode game."""
    correct_answers: int
    total_questions: int
    difficulty: str
    total_time_used: float
    score: int
    answers: list  # List of {"question_index": int, "correct": bool, "time_taken": float}

    @property
    def accuracy_percent(self) -> int:
        """Return accuracy percentage."""
        if self.total_questions == 0:
            return 0
        return round(self.correct_answers / self.total_questions * 100)

    @property
    def average_time_per_question(self) -> float:
        """Return average time per question in seconds."""
        if self.total_questions == 0:
            return 0
        return round(self.total_time_used / self.total_questions, 2)


def calculate_speed_score(
    correct_answers: int,
    total_questions: int,
    difficulty: str,
    total_time_used: float,
) -> int:
    """
    Calculate speed mode score based on:
    - Correct answers (base)
    - Difficulty level (multiplier)
    - Time efficiency (bonus for fast answers)
    """
    if difficulty not in DIFFICULTY_LEVELS or total_questions == 0:
        return 0

    # Base score: percentage correct
    base_score = (correct_answers / total_questions) * 100

    # Apply difficulty multiplier
    multiplier = DIFFICULTY_LEVELS[difficulty]["score_multiplier"]
    score = base_score * multiplier

    # Bonus for speed: extra points if answered faster than time limit
    time_limit = DIFFICULTY_LEVELS[difficulty]["time_per_question"] * total_questions
    if total_time_used < time_limit:
        time_saved = time_limit - total_time_used
        # Bonus: up to 20% of base score for being fast
        bonus = min((time_saved / time_limit) * 20, 20)
        score += bonus

    return int(round(score))


def get_difficulty_description(difficulty: str) -> dict:
    """Get description of a difficulty level."""
    if difficulty not in DIFFICULTY_LEVELS:
        return {}

    level = DIFFICULTY_LEVELS[difficulty]
    return {
        "name": difficulty.capitalize(),
        "time_per_question": level["time_per_question"],
        "score_multiplier": level["score_multiplier"],
        "description": f"{level['time_per_question']}s per question, {level['score_multiplier']}x score multiplier",
    }


def validate_difficulty(difficulty: str) -> bool:
    """Check if difficulty level is valid."""
    return difficulty in DIFFICULTY_LEVELS


def get_time_remaining(start_time: float, time_limit: float) -> float:
    """Get remaining time for a question."""
    elapsed = time.time() - start_time
    remaining = time_limit - elapsed
    return max(0, remaining)


def format_time_display(seconds: float) -> str:
    """Format time for display (e.g., '12.5s')."""
    return f"{seconds:.1f}s"
