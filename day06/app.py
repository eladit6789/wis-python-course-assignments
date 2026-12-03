import os
import random
import secrets
import time
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

from science_trivia import CHOICES, QUESTIONS_PER_GAME, calculate_score, load_questions
from speed_mode import (
    DIFFICULTY_LEVELS,
    calculate_speed_score,
    get_difficulty_description,
    validate_difficulty,
)


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
QUESTIONS = load_questions()
HISTORY_QUESTIONS = load_questions(
    Path(__file__).with_name("weizmann_history_trivia") / "questions.csv"
)
QUESTION_BANKS = {
    "science": QUESTIONS,
    "history": HISTORY_QUESTIONS,
}
CATEGORIES = sorted({question["category"] for question in QUESTIONS})


def render_setup(error=None, status=200):
    return (
        render_template(
            "index.html",
            categories=CATEGORIES,
            question_count=len(QUESTIONS),
            history_question_count=len(HISTORY_QUESTIONS),
            difficulties=DIFFICULTY_LEVELS,
            error=error,
        ),
        status,
    )


def get_game_questions():
    question_bank = QUESTION_BANKS.get(session.get("question_bank"))
    indices = session.get("question_indices")
    if (
        question_bank is None
        or not isinstance(indices, list)
        or len(indices) != QUESTIONS_PER_GAME
        or any(
            type(index) is not int or not 0 <= index < len(question_bank)
            for index in indices
        )
    ):
        return None
    return [question_bank[index] for index in indices]


@app.get("/")
def index():
    return render_setup()


@app.post("/start-speed")
def start_speed_game():
    """Start a speed mode game with difficulty selection."""
    quiz_type = request.form.get("quiz_type", "science")
    difficulty = request.form.get("difficulty", "medium")

    if not validate_difficulty(difficulty):
        return render_setup("Choose a valid difficulty level.", 400)

    if quiz_type == "history":
        eligible_indices = list(range(len(HISTORY_QUESTIONS)))
    elif quiz_type == "science":
        selected_categories = set(request.form.getlist("categories"))
        if not selected_categories or not selected_categories.issubset(CATEGORIES):
            return render_setup("Choose at least one listed science area.", 400)

        eligible_indices = [
            index
            for index, question in enumerate(QUESTIONS)
            if question["category"] in selected_categories
        ]
    else:
        return render_setup("Choose a listed quiz.", 400)

    question_bank = QUESTION_BANKS[quiz_type]
    if len(eligible_indices) < QUESTIONS_PER_GAME:
        if quiz_type == "history":
            return render_setup(
                f"The institute history quiz needs at least {QUESTIONS_PER_GAME} questions.",
                400,
            )
        return render_setup(
            f"Choose areas with at least {QUESTIONS_PER_GAME} questions to start a round.",
            400,
        )

    session.clear()
    session["question_bank"] = quiz_type
    session["question_indices"] = random.sample(eligible_indices, QUESTIONS_PER_GAME)
    session["question_index"] = 0
    session["answers"] = []
    session["speed_mode"] = True
    session["difficulty"] = difficulty
    session["game_start_time"] = time.time()
    return redirect(url_for("play_speed"))


@app.get("/play-speed")
def play_speed():
    """Display speed mode question with timer."""
    game_questions = get_game_questions()
    question_index = session.get("question_index")
    if (
        game_questions is None
        or type(question_index) is not int
        or not 0 <= question_index < QUESTIONS_PER_GAME
        or not session.get("speed_mode")
    ):
        return redirect(url_for("index"))

    difficulty = session.get("difficulty", "medium")
    time_per_question = DIFFICULTY_LEVELS[difficulty]["time_per_question"]

    question = game_questions[question_index]
    return render_template(
        "question_speed.html",
        question={
            "category": question["category"],
            "question": question["question"],
            "choices": [(choice, question[choice]) for choice in CHOICES],
        },
        question_number=question_index + 1,
        total_questions=QUESTIONS_PER_GAME,
        difficulty=difficulty,
        time_per_question=time_per_question,
    )


@app.post("/answer-speed")
def submit_speed_answer():
    """Submit answer in speed mode and track time."""
    game_questions = get_game_questions()
    question_index = session.get("question_index")
    if (
        game_questions is None
        or type(question_index) is not int
        or not 0 <= question_index < QUESTIONS_PER_GAME
        or not session.get("speed_mode")
    ):
        return redirect(url_for("index"))

    if request.form.get("question_index") != str(question_index):
        abort(400, description="This answer was already submitted or is out of date.")

    answer = request.form.get("answer", "").strip().upper()
    if answer not in CHOICES:
        flash("Choose A, B, C, or D before continuing.", "error")
        return redirect(url_for("play_speed"))

    # Calculate time taken for this question
    time_taken = float(request.form.get("time_taken", 0))

    question = game_questions[question_index]
    answers = session.get("answers", [])
    answers.append(
        {
            "question_index": session["question_indices"][question_index],
            "answer": answer,
            "correct": answer == question["answer"].strip().upper(),
            "time_taken": time_taken,
        }
    )
    session["answers"] = answers
    session["question_index"] = question_index + 1

    if session["question_index"] == QUESTIONS_PER_GAME:
        return redirect(url_for("results_speed"))
    return redirect(url_for("play_speed"))


@app.get("/results-speed")
def results_speed():
    """Display speed mode results with score breakdown."""
    game_questions = get_game_questions()
    answers = session.get("answers")
    difficulty = session.get("difficulty", "medium")
    game_start_time = session.get("game_start_time", time.time())

    if (
        game_questions is None
        or not isinstance(answers, list)
        or len(answers) != QUESTIONS_PER_GAME
        or not session.get("speed_mode")
    ):
        return redirect(url_for("index"))

    correct_answers = sum(answer["correct"] for answer in answers)
    total_time_used = time.time() - game_start_time
    speed_score = calculate_speed_score(
        correct_answers, QUESTIONS_PER_GAME, difficulty, total_time_used
    )
    accuracy = round(correct_answers / QUESTIONS_PER_GAME * 100)
    avg_time = round(total_time_used / QUESTIONS_PER_GAME, 2)

    review = []
    for question, answer in zip(game_questions, answers):
        review.append(
            {
                "question": question["question"],
                "selected": question[answer["answer"]],
                "correct_answer": question[question["answer"].strip().upper()],
                "explanation": question["explanation"],
                "correct": answer["correct"],
                "time_taken": round(answer.get("time_taken", 0), 2),
            }
        )

    return render_template(
        "results_speed.html",
        correct_answers=correct_answers,
        total_questions=QUESTIONS_PER_GAME,
        speed_score=speed_score,
        difficulty=difficulty,
        total_time=round(total_time_used, 2),
        average_time=avg_time,
        accuracy=accuracy,
        review=review,
    )



@app.post("/start")
def start_game():
    quiz_type = request.form.get("quiz_type", "science")
    if quiz_type == "history":
        eligible_indices = list(range(len(HISTORY_QUESTIONS)))
    elif quiz_type == "science":
        selected_categories = set(request.form.getlist("categories"))
        if not selected_categories or not selected_categories.issubset(CATEGORIES):
            return render_setup("Choose at least one listed science area.", 400)

        eligible_indices = [
            index
            for index, question in enumerate(QUESTIONS)
            if question["category"] in selected_categories
        ]
    else:
        return render_setup("Choose a listed quiz.", 400)

    question_bank = QUESTION_BANKS[quiz_type]
    if len(eligible_indices) < QUESTIONS_PER_GAME:
        if quiz_type == "history":
            return render_setup(
                f"The institute history quiz needs at least {QUESTIONS_PER_GAME} questions.",
                400,
            )
        return render_setup(
            f"Choose areas with at least {QUESTIONS_PER_GAME} questions to start a round.",
            400,
        )

    session.clear()
    session["question_bank"] = quiz_type
    session["question_indices"] = random.sample(eligible_indices, QUESTIONS_PER_GAME)
    session["question_index"] = 0
    session["answers"] = []
    session["speed_mode"] = False
    return redirect(url_for("play"))


@app.get("/play")
def play():
    game_questions = get_game_questions()
    question_index = session.get("question_index")
    if (
        game_questions is None
        or type(question_index) is not int
        or not 0 <= question_index < QUESTIONS_PER_GAME
    ):
        return redirect(url_for("index"))

    question = game_questions[question_index]
    return render_template(
        "question.html",
        question={
            "category": question["category"],
            "question": question["question"],
            "choices": [(choice, question[choice]) for choice in CHOICES],
        },
        question_number=question_index + 1,
        total_questions=QUESTIONS_PER_GAME,
    )


@app.post("/answer")
def submit_answer():
    game_questions = get_game_questions()
    question_index = session.get("question_index")
    if (
        game_questions is None
        or type(question_index) is not int
        or not 0 <= question_index < QUESTIONS_PER_GAME
    ):
        return redirect(url_for("index"))

    if request.form.get("question_index") != str(question_index):
        abort(400, description="This answer was already submitted or is out of date.")

    answer = request.form.get("answer", "").strip().upper()
    if answer not in CHOICES:
        flash("Choose A, B, C, or D before continuing.", "error")
        return redirect(url_for("play"))

    question = game_questions[question_index]
    answers = session.get("answers", [])
    answers.append(
        {
            "question_index": session["question_indices"][question_index],
            "answer": answer,
            "correct": answer == question["answer"].strip().upper(),
        }
    )
    session["answers"] = answers
    session["question_index"] = question_index + 1

    if session["question_index"] == QUESTIONS_PER_GAME:
        return redirect(url_for("results"))
    return redirect(url_for("play"))


@app.get("/results")
def results():
    game_questions = get_game_questions()
    answers = session.get("answers")
    if (
        game_questions is None
        or not isinstance(answers, list)
        or len(answers) != QUESTIONS_PER_GAME
    ):
        return redirect(url_for("index"))

    correct_answers = sum(answer["correct"] for answer in answers)
    score = calculate_score(correct_answers, QUESTIONS_PER_GAME)
    review = []
    for question, answer in zip(game_questions, answers):
        review.append(
            {
                "question": question["question"],
                "selected": question[answer["answer"]],
                "correct_answer": question[question["answer"].strip().upper()],
                "explanation": question["explanation"],
                "correct": answer["correct"],
            }
        )

    return render_template(
        "results.html",
        correct_answers=correct_answers,
        total_questions=QUESTIONS_PER_GAME,
        score=score,
        review=review,
    )


@app.get("/new-game")
def new_game():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
