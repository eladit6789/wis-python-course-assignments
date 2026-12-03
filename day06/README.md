# Day 06 — Science Showdown with Speed Mode

This folder extends the day 4 assignment with a **new Speed Mode feature** — a timed quiz challenge where accuracy, speed, and difficulty combine to create competitive scoring.

## What's New in Day 06

### 🚀 Speed Mode Features
- **Three difficulty levels**: Easy (30s), Medium (15s), Hard (10s) per question
- **Dynamic scoring**: Base score multiplied by difficulty, with speed bonuses
- **Real-time timer**: Visual countdown with warning when time is running low
- **Performance tracking**: Accuracy, average time per question, and detailed answer review
- **Score calculation**: Speed Mode combines correct answers, time efficiency, and difficulty:
  - Base score = percentage correct
  - Apply difficulty multiplier (1x, 1.5x, or 2x)
  - Add bonus for answering faster than time limit (up to 20% bonus)

### Original Features (Preserved from Day 04)
- **Science trivia quiz**: Choose categories, answer 5 questions
- **Weizmann history quiz**: Test knowledge of the Institute
- **DNA calculator**: Separate app for sequence analysis
- **Command-line game**: Original Python implementation still available

## Run the web app

From the repository root, install dependencies and start Flask:

```text
python -m pip install -r day06/requirements.txt
python day06/app.py
```

On Windows with Anaconda:

```powershell
$python = "$env:USERPROFILE\anaconda3\python.exe"
& $python -m pip install -r day06\requirements.txt
& $python day06\app.py
```

Open <http://127.0.0.1:5000> in a browser.

### Speed Mode Gameplay
1. Select **Speed Mode** from the home page
2. Choose difficulty level (Easy, Medium, or Hard)
3. Select quiz type (Science or Weizmann History)
4. For science quizzes, select categories
5. Answer questions within the time limit
6. View results with detailed scoring breakdown

## Run the separate DNA calculator app

In another terminal, from the repository root:

```text
python day06/dna_app.py
```

Open <http://127.0.0.1:5001> in a browser.

## Run the Day 06 tests

```text
python -m unittest discover -s day06 -p "test_*.py"
```

Or run specific test modules:

```text
python -m pytest day06/test_speed_mode.py -v
python -m pytest day06/test_app.py -v
python -m pytest day06/test_science_trivia.py -v
python -m pytest day06/test_dna_app.py -v
```

## Files

### New Speed Mode Files
- `speed_mode.py` — Speed mode game logic, scoring calculations, and difficulty levels
- `test_speed_mode.py` — Comprehensive tests for speed mode (21 test cases)
- `templates/question_speed.html` — Speed mode question display with live timer
- `templates/results_speed.html` — Speed mode results with score breakdown and review

### Core App Files
- `app.py` — Flask routes for both classic and speed modes
- `dna_app.py` — Separate Flask app for DNA composition calculator
- `science_trivia.py` — Shared business logic for both game types
- `questions.csv` — Science trivia question bank
- `weizmann_history_trivia/questions.csv` — 50-question history bank

### Templates & Styling
- `templates/index.html` — Home page with both game modes and difficulty selector
- `templates/question.html` — Classic mode question display
- `templates/question_speed.html` — Speed mode question with timer
- `templates/results.html` — Classic mode results
- `templates/results_speed.html` — Speed mode results with performance stats
- `templates/dna.html` — DNA calculator interface
- `static/style.css` — Shared styling for all pages

### Tests
- `test_app.py` — Tests for Flask routes and game flow
- `test_dna_app.py` — Tests for DNA calculator
- `test_science_trivia.py` — Business logic tests
- `test_speed_mode.py` — Comprehensive speed mode tests (NEW)

### Documentation
- `README-day03.md` — Original day 3 instructions
- `weizmann_history_trivia/` and `training/` — Preserved project files

## Speed Mode Technical Details

### Score Calculation
```python
base_score = (correct_answers / total_questions) * 100
score = base_score * difficulty_multiplier
if total_time_used < time_limit:
    time_saved_percent = (time_limit - total_time_used) / time_limit
    bonus = min(time_saved_percent * 20, 20)
    score += bonus
```

### Difficulty Levels
| Level  | Time/Question | Multiplier | Description |
|--------|---------------|-----------|-------------|
| Easy   | 30s           | 1.0x      | Relaxed pace, standard scoring |
| Medium | 15s           | 1.5x      | Balanced challenge with bonus |
| Hard   | 10s           | 2.0x      | Speed test with highest rewards |

### Browser-Based Timer
- Uses JavaScript for client-side countdown
- Automatically submits answer if time expires
- Shows remaining time with visual indicators
- Tracks time taken per question for detailed review

## Interaction with AI

I worked with an AI assistant to design and implement the Speed Mode feature:

1. **Feature Design**: Determined difficulty levels, time limits, and scoring formula
2. **Code Implementation**: Created `speed_mode.py` module with all business logic
3. **Testing**: Wrote comprehensive test suite with 21 test cases covering:
   - Score calculations for all difficulties
   - Time bonus logic
   - Edge cases (zero questions, negative time, invalid difficulty)
   - Data structure validation
4. **Frontend Development**: Built interactive templates with:
   - Real-time timer with JavaScript countdown
   - Visual difficulty indicators and badges
   - Performance stats and detailed answer review
5. **Integration**: Extended Flask app routes to support both classic and speed modes without conflicts

The AI helped ensure robust error handling, clean code structure, and comprehensive testing from the start.

## Running the Full Test Suite

```text
python -m pytest day06/ -v
```

Expected output: 35+ tests passing across all modules

## Original Day 04 Features

For information about the science trivia quiz, Weizmann history quiz, DNA calculator, and command-line game, see [`README-day03.md`](README-day03.md).
