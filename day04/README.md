# Day 04 — Science Showdown Web App

This folder preserves the complete day 3 assignment, including its original command-line game, browser game, question bank, and training exercise. The `app.py` quiz app reuses the original Python question loader, answer choices, round length, and score calculation. The DNA calculator runs as a separate Flask app.

The original day 3 instructions are preserved in [`README-day03.md`](README-day03.md).

## Run the web app

From the repository root, install the day 4 dependency and start Flask:

```text
python -m pip install -r day04/requirements.txt
python day04/app.py
```

On Windows, if `python` opens the Microsoft Store or is not recognized, use the path to your installed Python interpreter for both commands. For a standard Anaconda installation in your user folder, run these in PowerShell from the repository root:

```powershell
$python = "$env:USERPROFILE\anaconda3\python.exe"
& $python -m pip install -r day04\requirements.txt
& $python day04\app.py
```

Use the same interpreter for installing dependencies and starting the app. If Anaconda is installed elsewhere, replace the path with the location of its `python.exe`.

Open <http://127.0.0.1:5000> in a browser. Choose either the science trivia or the Weizmann Institute history quiz. The science quiz lets you select one or more science areas; both quizzes ask five questions and show your score and answer review when the round is complete. The history quiz draws from a 50-question bank covering the Institute's founding and early leadership, Chaim Weizmann, WEIZAC, and later research and education milestones. It uses `weizmann_history_trivia/questions.csv`.

## Run the separate DNA calculator app

In another terminal, from the repository root, run:

```text
python day04/dna_app.py
```

If `python` is not recognized on Windows, run `& $python day04\dna_app.py` in the same PowerShell session after setting `$python` as shown above.

Open <http://127.0.0.1:5001> in a browser. Enter a sequence containing A, C, G, and T to see individual nucleotide percentages and combined CG/AT percentages. Spaces and line breaks are ignored, and one optional FASTA header is supported. Multiple FASTA records are rejected rather than combined. This app reuses the calculation function from `training/dna_composition.py`. It runs independently of the quiz app; both apps can be running at the same time.

To run with a stable Flask session key, set `FLASK_SECRET_KEY` in your environment before starting the app. Without it, the app generates a temporary key each time it starts.

## Run the preserved command-line game

From the repository root, run:

```text
python day04/science_trivia.py
```

It uses the copied `questions.csv` file and remains separate from the Flask interface.

## Run the Day 04 tests

```text
python -m unittest discover -s day04 -p "test_*.py"
```

On Windows, use the same interpreter as the app: `& $python -m unittest discover -s day04 -p "test_*.py"`.

## Files

- `app.py` — Flask routes and web game flow.
- `dna_app.py` — separate Flask app for the DNA calculator (port 5001).
- `templates/` and `static/` — server-rendered game, calculator pages, and styles.
- `science_trivia.py` — preserved command-line implementation and shared business logic.
- `questions.csv` — copied question bank used by both Python game interfaces.
- `weizmann_history_trivia/questions.csv` — 50-question bank for the Institute history quiz in the Flask app.
- `test_app.py` — tests for the Flask quiz.
- `test_dna_app.py` — tests for the DNA calculator.
- `test_science_trivia.py` — business-logic tests for question loading and validation, scoring, category selection, answers, and game rounds.
- `science_trivia.html`, `science_trivia.js`, and `science_trivia.css` — preserved day 3 browser version.
- `README-day03.md` — the original day 3 instructions.
- `weizmann_history_trivia/` and `training/` — preserved day 3 project and practice files.
