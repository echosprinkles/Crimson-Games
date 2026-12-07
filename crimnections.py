#we wrote the framework and had claude look over it
#crimnections.py is the harvard version of connections

import random
import re
import sqlite3
from contextlib import closing
from datetime import date, datetime, time, timedelta

from flask import Blueprint, current_app, jsonify, render_template, request, session

from yardle import DEFAULT_DATABASE, EASTERN, today # shared Easter-time "today"

#global variables for name and date we are starting at and 4 words per group and number of mistakes allowed
GAME = "crimnections"
GROUP_SIZE = 4
MAX_MISTAKES = 4
START_DATE = date(2026, 12, 5)

#opens the sql database
def get_db():
    db = sqlite3.connect(current_app.config.get("DATABASE", DEFAULT_DATABASE))
    db.row_factory = sqlite3.Row
    return db

#which puzzle number a day is
def puzzle_number(day):
    return (day - START_DATE).days + 1

#the 4 difficulty levels
def load_levels(db):
    return[dict(r) for r in db.execute("SELECT level, name, blurb, emoji FROM crimnections_levels ORDER BY level")]

#today's puzzle and it cycles through every puzzle with one per day
def load_puzzle(db, day):
    ids = [r[0] for r in db.execute("SELECT id FROM crimnections_puzzles ORDER BY id")]
    if not ids:
        raise RuntimeError("No Crimnections puzzles: is schema_crimnections.sql loaded?")
    puzzle_id = ids[(day - START_DATE).days % len(ids)]
    title = db.execute("SELECT title FROM crimnections_puzzles WHERE id = ?", (puzzle_id,)).fetchone()[0]
    groups = [
        {"level": r["level"], "category": r["category"],
         "words": [r["word1"], r["word2"], r["word3"], r["word4"]]}
        for r in db.execute("SELECT * FROM crimnections_groups WHERE puzzle_id = ? ORDER BY level", (puzzle_id,))
    ]
    return {"id": puzzle_id, "title": title, "groups": groups}

#saves a finished game to the leaderboard
def save_play(user_id, day, won, num_guesses, points):
    try:
        with closing(get_db()) as db, db:
            db.execute(
                "INSERT OR IGNORE INTO plays (user_id, game, date, result, num_guesses, score) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, GAME, day.isoformat(), "win" if won else "loss", num_guesses, points),
            )
    except sqlite3.Error as e:
        current_app.logger.warning("Crimnections: could not save play: %s", e)

#which group a word belongs to
def level_of(word, groups):
    for g in groups:
        if word in g["words"]:
            return g["level"]
    raise ValueError(word)

#is this guess a whole group? if not, was it one word away?
def check_guess(guess,groups):
    counts = [len(set(guess) & set(g["words"])) for g in groups]
    best = max(counts)
    if best == GROUP_SIZE:
        return groups[counts.index(best)]["level"], False
    return None, best == GROUP_SIZE - 1

#rebuilds the game from the list of guesses:
def replay(guesses, groups):
    solved, mistakes = [], 0
    for guess in guesses:
        level, _ = check_guess(guess, groups)
        if level is None:
            mistakes += 1
        elif level not in solved:
            solved.append(level)
    if len(solved) == len(groups):
        status = "won"
    elif mistakes >= MAX_MISTAKES:
        status = "lost"
    else:
        status = "playing"
    return {"solved": solved, "mistakes": mistakes, "status": status}

#1 point per group found plus 1 per mistake left over if you win
def points(game):
    bonus = MAX_MISTAKES - game["mistakes"] if game["status"] == "won" else 0
    return len(game["solved"]) + bonus

#checks a guess
def validate_guess(raw, guesses, groups, solved):
    if not isinstance(raw, list) or len(raw) != GROUP_SIZE or not all(isinstance(w, str) for w in raw):
        return None, f"Pick exactly {GROUP_SIZE} words.", 400
    words = [w.strip().upper() for w in raw]
    if len(set(words)) != GROUP_SIZE:
        return None, f"Pick {GROUP_SIZE} different words.", 400
    open_words = {w for g in groups if g["level"] not in solved for w in g["words"]}
    if not set(words) <= open_words:
        return None, "Those words aren't on the board.", 400
    if any(set(words) == set(g) for g in guesses):
        return None, "You already tried that one.", 409
    return words, None, None

#shuffles the 16 words the same way all day so refreshing does not move them
def board_order(day, groups):
    words = [w for g in groups for w in g["words"]]
    random.Random(f"{GAME}-{day.isoformat()}").shuffle(words)
    return words

#seconds until midnight in cambridge (for the countdown)
def seconds_until_next(now=None):
    now = now or datetime.now(EASTERN)
    midnight = datetime.combine(now.astimezone(EASTERN).date() + timedelta(days=1), time(0), EASTERN)
    return max(0, int((midnight - now).total_seconds()))

#today's guesses
def load_guesses(day):
    saved = session.get(GAME)
    if not saved or saved.get("date") != day.isoformat():
        return []
    return [list(g) for g in saved.get("guesses", [])]

#remembers today's guesses so a refresh doesn't lose them
def store_guesses(day, guesses):
    session[GAME] = {"date": day.isoformat(), "guesses": guesses}

#the following function was generated with the help of claude and then modified
def public_state(day, puzzle, guesses, levels):
    groups = puzzle["groups"]
    game = replay(guesses, groups)
    over = game["status"] != "playing"
    by_level = {g["level"]: g for g in groups}
    found = set(game["solved"])
    return {
        "puzzle": puzzle_number(day),
        "title": puzzle["title"],
        "status": game["status"],
        "mistakes": game["mistakes"],
        "maxMistakes": MAX_MISTAKES,
        "levels": levels,
        "solved": [by_level[lvl] for lvl in game["solved"]],
        "remaining": [w for w in board_order(day, groups) if level_of(w, groups) not in found],
        # only at the end: the groups you missed, the colors of every guess (for sharing), and points
        "missed": [g for g in groups if g["level"] not in found] if over else [],
        "history": [[level_of(w, groups) for w in g] for g in guesses] if over else [],
        "points": points(game) if over else None,
        "maxPoints": len(groups) + MAX_MISTAKES,
        "nextIn": seconds_until_next(),
    }


crimnections_bp = Blueprint("crimnections", __name__, url_prefix="/crimnections")

#the crimnections page itself
@crimnections_bp.route("/")
def index():
    with closing(get_db()) as db:
        levels = load_levels(db)
    return render_template("crimnections/index.html", levels=levels, max_mistakes=MAX_MISTAKES)

#today's board as data
@crimnections_bp.route("/state")
def state():
    day = today()
    with closing(get_db()) as db:
        puzzle, levels = load_puzzle(db, day), load_levels(db)
    return jsonify(public_state(day, puzzle, load_guesses(day), levels))

#crimnections.js sends each guess of 4 words here
@crimnections_bp.route("/guess", methods=["POST"])
def guess():
    day = today()
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}

    client_puzzle = data.get("puzzle")
    if client_puzzle is not None and client_puzzle != puzzle_number(day):
        return jsonify({"error": "A new Crimnections is out! Reloading...", "stale": True}), 409

    with closing(get_db()) as db:
        puzzle, levels = load_puzzle(db, day), load_levels(db)
    groups = puzzle["groups"]
    guesses = load_guesses(day)
    before = replay(guesses, groups)
    if before["status"] != "playing":
        return jsonify({"error": "Today's puzzle is already finished."}), 409

    words, error, code = validate_guess(data.get("words"), guesses, groups, before["solved"])
    if error:
        return jsonify({"error": error, "repeat": code == 409}), code

    guesses.append(words)
    store_guesses(day, guesses)
    level, one_away = check_guess(words, groups)
    after = replay(guesses, groups)

    if after["status"] != "playing" and session.get("user_id"):
        save_play(session["user_id"], day, after["status"] == "won", len(guesses), points(after))

    return jsonify({
        "result": {"correct": level is not None, "level": level, "oneAway": one_away},
        "state": public_state(day, puzzle, guesses, levels),
    })
