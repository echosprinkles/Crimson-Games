import os
import re
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import date, datetime
from zoneinfo import ZoneInfo

from flask import Blueprint, current_app, jsonify, render_template, request, session

# Constants

GAME = "yardle"
WORD_LENGTH = 5
MAX_GUESSES = 6
EASTERN = ZoneInfo("America/New_York")
START_DATE = date(2026, 12, 1)

# Colors as the server reports them. The front end maps these to CSS classes
# and to the share emoji (green -> 🟩, yellow -> 🟨, gray -> ⬛).
GREEN, YELLOW, GRAY = "green", "yellow", "gray"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DEFAULT_DATABASE = os.path.join(BASE_DIR, "crimson.db")

# Exactly five letters A-Z, nothing else.
WORD_PATTERN = re.compile(r"^[A-Z]{5}$")

# Word lists (loaded once, when the module is imported)

def load_words(path):
    words = []
    if not os.path.exists(path):
        return words
    with open(path, encoding="utf-8") as f:
        for line in f:
            word = line.strip().upper()
            if word and not word.startswith("#"):
                words.append(word)
    return words

ANSWERS = []
for _word in load_words(os.path.join(DATA_DIR, "answers.txt")):
    if WORD_PATTERN.match(_word) and _word not in ANSWERS:
        ANSWERS.append(_word)

GUESSES = load_words(os.path.join(DATA_DIR, "guesses.txt"))

VALID_WORDS = set(ANSWERS) | {w for w in GUESSES if WORD_PATTERN.match(w)}

# Dates and puzzle numbers

def today(now=None):
    if now is None:
        now = datetime.now(EASTERN)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=EASTERN)
    return now.astimezone(EASTERN).date()

def puzzle_number(day):
    return (day - START_DATE).days + 1

def fallback_answer(day, answers=None):
    answers = ANSWERS if answers is None else answers
    if not answers: 
        raise RuntimeError("data/answers.txt has no valid answers")
    return answers[(day - START_DATE).days % len(answers)]

# Database helpers (plain sqlite3, so Yardle works with or without the cs50 library)

def get_db():
    path = current_app.config.get("DATABASE", DEFAULT_DATABASE)
    return sqlite3.connect(path)

def get_answer(day):
    try: 
        with closing(get_db()) as db:
            row = db.execute(
                "SELECT word FROM yardle_answers WHERE date = ?", (day.isoformat(),)
            ).fetchone()
    except sqlite3.Error:
        # The table doesn't exist yet (seed_yardle.py hasn't been run). Still playable.
        row = None
    if row and WORD_PATTERN.match(row[0].upper()):
        return row[0].upper()
    return fallback_answer(day)

def save_play(user_id, day, result, num_guesses):
    try:
        with closing(get_db()) as db:
            with db:  # commits the transaction
                db.execute(
                    "INSERT OR IGNORE INTO plays (user_id, game, date, result, num_guesses) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (user_id, GAME, day.isoformat(), result, num_guesses),
                )
    except sqlite3.Error as e:
        # If saving stats fails, the game should still work: log it and move on.
        current_app.logger.warning("Yardle: could not save play: %s", e)

# Game logic (pure functions, no Flask)

def score(guess, answer):
    guess, answer = guess.upper(), answer.upper()
    colors = [GRAY] * WORD_LENGTH
    remaining = Counter()

    # Pass 1: greens, and count the answer letters left over.
    for i in range(WORD_LENGTH):
        if guess[i] == answer[i]:
            colors[i] = GREEN
        else:
            remaining[answer[i]] += 1

    # Pass 2: yellows, only while that letter's count is above zero.
    for i in range(WORD_LENGTH):
        if colors[i] == GREEN:
            continue
        letter = guess[i]
        if remaining[letter] > 0:
            colors[i] = YELLOW
            remaining[letter] -= 1

    return colors

def validate_guess(raw, valid_words=None, answer=None):
    valid_words = VALID_WORDS if valid_words is None else valid_words
    if not isinstance(raw, str):
        return None, "Guess must be text"
    word = raw.strip().upper()
    if not WORD_PATTERN.match(word):
        return None, "Guess must be 5 letters"
    if word not in valid_words and word != answer:
        return None, "Not in word list"
    return word, None

def game_status(guesses, answer):
    if answer in guesses:
        return "won"
    if len(guesses) >= MAX_GUESSES:
        return "lost"
    return "playing"

def load_guesses(day):
    saved = session.get("yardle")
    if not saved or saved.get("date") != day.isoformat():
        return []
    return list(saved.get("guesses", []))

def store_guesses(day, guesses, status):
    session["yardle"] = {"date": day.isoformat(), "guesses": guesses, "status": status}

def board_state(day, guesses, answer):
    status = game_status(guesses, answer)
    return {
        "puzzle": puzzle_number(day),
        "status": status,
        "guesses": [{"word": g, "colors": score(g, answer)} for g in guesses],
        "maxGuesses": MAX_GUESSES,
        "answer": answer if status != "playing" else None,
    }

# Routes
yardle_bp = Blueprint("yardle", __name__, url_prefix="/yardle")

@yardle_bp.route("/")
def index():
    return render_template("yardle/index.html", max_guesses=MAX_GUESSES, word_length=WORD_LENGTH)

@yardle_bp.route("/state")
def state():
    day = today()
    return jsonify(board_state(day, load_guesses(day), get_answer(day)))

@yardle_bp.route("/guess", methods=["POST"])
def guess():
    day = today()  # read once, so the whole request is about the same day
    data = request.get_json(silent=True)
    if not isinstance(data, dict):   # missing, invalid, or e.g. a JSON list: treat as empty
        data = {}

    # Midnight check: if the page is showing yesterday's puzzle, don't score a
    # guess against today's word; tell the browser to reload.
    client_puzzle = data.get("puzzle")
    if client_puzzle is not None and client_puzzle != puzzle_number(day):
        return jsonify({"error": "A new Yardle is out! Reloading...", "stale": True}), 409

    answer = get_answer(day)
    guesses = load_guesses(day)

    if game_status(guesses, answer) != "playing":
        return jsonify({"error": "Today's game is already over"}), 409

    word, error = validate_guess(data.get("guess"), answer=answer)
    if error:
        return jsonify({"error": error}), 400

    guesses.append(word)
    status = game_status(guesses, answer)   # "won", "lost" (6th miss), or "playing"
    store_guesses(day, guesses, status)     # a finished game is marked as such in the session

    # Logged-in players get the result (win OR loss) saved when the game ends. Guests just play.
    if status != "playing" and session.get("user_id"):
        save_play(session["user_id"], day, "win" if status == "won" else "loss", len(guesses))

    return jsonify({
        "word": word,
        "colors": score(word, answer),
        "status": status,
        "puzzle": puzzle_number(day),
        "answer": answer if status != "playing" else None,  # revealed only at the end
    })
