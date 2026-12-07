#we wrote the framework and had claude look over it
#fakenews.py: fake news crimson
#each game is 5 rounds, each pairing a real crimson headline with a made-up one

import json
import os
import random
import re
import secrets
import sqlite3
from contextlib import closing

from flask import Blueprint, current_app, jsonify, render_template, request, session
from yardle import today

import crimson_scraper

#the name saved in the plays table, 5 rounds per game, the fake headlines file,
#and how many recent games to avoid repeating headlines from
GAME = "fakenews"
ROUNDS = 5
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAKES_FILE = os.path.join(BASE_DIR, "data", "fakenews_fakes.json")
RECENT_GAMES = 3

#the bundle of fake news pages: every address starts with /fakenews
fakenews_bp = Blueprint("fakenews", __name__, url_prefix="/fakenews")

#opens the database
def get_db():
    db = sqlite3.connect(current_app.config.get("DATABASE", crimson_scraper.DEFAULT_DATABASE))
    db.row_factory = sqlite3.Row
    return db

#a simplified headline (lowercase, no punctuation) for comparing headlines
def _key(title):
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()

#reads the made-up headlines and their sections from the json file
def read_fakes(path=FAKES_FILE):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return [(t.strip(), section) for section, titles in data["sections"].items() for t in titles if t.strip()]

#copies the made-up headlines into the database (app.py runs this on start)
def load_fakes(database, path=FAKES_FILE):
    crimson_scraper.migrate(database)
    fakes = read_fakes(path)
    with closing(sqlite3.connect(database)) as db, db:
        db.executemany("INSERT INTO fakenews_fakes (title, section) VALUES (?, ?)"
                       "ON CONFLICT (title) DO UPDATE SET section = excluded.section", fakes)
    return len(fakes)

#the real and fake headlines used in your recent games
def recent_ids(db, game_ids):
    if not game_ids:
        return set(), set()
    marks = ",".join("?" * len(game_ids))
    rows = db.execute(f"SELECT article_id, fake_id FROM fakenews_rounds WHERE game_id IN ({marks})",
                      game_ids).fetchall()
    return {r["article_id"] for r in rows}, {r["fake_id"] for r in rows}

#picks 5 rounds: a real headline and a fake one, from the same section when possible,
#avoiding headlines from your recent games, with the real one randomly on side a or b
def pick_rounds(db, avoid_articles=(), avoid_fakes=(), rng=random):
    articles = db.execute("SELECT id, title, section FROM fakenews_articles WHERE image_url IS NOT NULL").fetchall()
    real_titles = {_key(a["title"]) for a in articles}
    fakes = [f for f in db.execute("SELECT id, title, section FROM fakenews_fakes").fetchall()
        if _key(f["title"]) not in real_titles]
    if len(articles) < ROUNDS or len(fakes) < ROUNDS:
        return None

    fresh_articles = [a for a in articles if a["id"] not in set(avoid_articles)]
    chosen = rng.sample(fresh_articles if len(fresh_articles) >= ROUNDS else articles, ROUNDS)

    avoid_fakes, used, rounds = set(avoid_fakes), set(), []
    for article in chosen:
        section = section_label(article["section"])
        for ok in (lambda f: section_label(f["section"]) == section and f["id"] not in avoid_fakes,
                   lambda f: section_label(f["section"]) == section,
                   lambda f: f["id"] not in avoid_fakes,
                   lambda f: True):
            options = [f for f in fakes if f["id"] not in used and ok(f)]
            if options:
                break
        fake = rng.choice(options)
        used.add(fake["id"])
        rounds.append((article["id"], fake["id"], rng.randint(0,1)))
    return rounds

#the section to show, or "News" if it's missing
def section_label(section):
    return section or "News"

#every round of a game with its real and fake headline
def round_rows(db, game_id):
    return db.execute(
        "SELECT r.*, a.title AS real_title, a.section AS real_section, a.url, a.image_url, a.description, "
        "a.published, f.title AS fake_title, f.section AS fake_section FROM fakenews_rounds r "
        "JOIN fakenews_articles a ON a.id = r.article_id JOIN fakenews_fakes f ON f.id = r.fake_id "
        "WHERE r.game_id = ? ORDER BY r.round", (game_id,)).fetchall()

#the two headlines for a round in a/b order
def headlines(row):
    pair = [row["fake_title"], row["fake_title"]]
    pair[row["real_side"]] = row["real_title"]
    return pair

#the two section labels for a round in a/b order
def sections(row):
    pair = [section_label(row["fake_section"])] * 2
    pair[row["real_side"]] = section_label(row["real_section"])
    return pair

#the real story for an answered round: photo, link and description
def reveal(row):
    return {
        "round": row["round"],
        "choice": row["choice"],
        "correct": bool(row["correct"]),
        "realSide": row["real_side"],
        "article": {"title": row["real_title"], "section": section_label(row["real_section"]), "url": row["url"], "image": row["image_url"],
                    "description": row["description"], "published": row["published"]},
    }

#everything the browser is allowed to see about a game
def public_state(rows):
    answered = [r for r in rows if r["choice"] is not None]
    return {
        "rounds": len(rows),
        "headlines": [headlines(r) for r in rows],
        "sections": [sections(r) for r in rows],
        "answered": [reveal(r) for r in answered],
        "current": len(answered),
        "score": sum(1 for r in answered if r["correct"]),
        "done": len(answered) == len(rows),
    }

#saves a finished game to the leaderboard (first game each day only)
def record_play_if_first_today(db, rows):
    user_id = session.get("user_id")
    if not user_id or any(r["choice"] is None for r in rows):
        return
    score = sum(1 for r in rows if r["correct"])
    try:
        with db:
            db.execute("INSERT OR IGNORE INTO plays (user_id, game, date, result, num_guesses, score) "
                       "VALUES (?, ?, ?, ?, ?, ?)",
                       (user_id, GAME, today().isoformat(), "win" if score >= 3 else "loss", ROUNDS, score))
    except sqlite3.Error as e:
        current_app.logger.warning("Fake News Crimson: could not save play: %s", e)

#the game in progress, remembered in the session cookie
def current_game(db):
    game_id = session.get("fakenews_game")
    if not game_id:
        return None, []
    rows = round_rows(db, game_id)
    return (game_id, rows) if rows else (None, [])


#the fake news page itself, with today's date and headline counts
@fakenews_bp.route("/")
def index():
    with closing(get_db()) as db:
        articles = db.execute("SELECT COUNT(*) FROM fakenews_Articles WHERE image_url IS NOT NULL").fetchone()[0]
        fakes = db.execute("SELECT COUNT(*) FROM fakenews_fakes").fetchone()[0]
    day = today()
    return render_template("fakenews/index.html", rounds=ROUNDS, article_count = articles, fake_count = fakes, 
                           date_line=f"{day:%A, %B} {day.day}, {day.year}", volume=day.year - 1872)

#your game in progress, if there is one
@fakenews_bp.route("/state")
def stat():
    with closing(get_db()) as db:
        game_id, rows = current_game(db)
        if not game_id:
            return jsonify({"game": None})
        return jsonify({"game": public_state(rows)})

#starts a new game
@fakenews_bp.route("/new", methods=["POST"])
def new_game():
    with closing(get_db()) as db:
        recent = [g for g in session.get("fakenews_recent", []) if isinstance(g, str)][:RECENT_GAMES]
        rounds = pick_rounds(db, *recent_ids(db, recent))
        if rounds is None:
            return jsonify({"error": "Still collecting headlines from The Crimson. Try again in a minute!"}), 503
        game_id = secrets.token_hex(16)
        with db:
            db.execute("INSERT INTO fakenews_games (id, user_id) VALUES (?, ?)", (game_id, session.get("user_id")))
            db.executemany("INSERT INTO fakenews_rounds (game_id, round, article_id, fake_id, real_side) "
                           "VALUES (?, ?, ?, ?, ?)", [(game_id, i, a, f, s) for i, (a, f, s) in enumerate(rounds)])
            session["fakenews_game"] = game_id
            session["fakenews_recent"] = ([game_id] + session.get("fakenews_recent", []))[:RECENT_GAMES]
            return jsonify({"game": public_state(round_rows(db, game_id))})

#records your pick for the current round and reveals the real story
@fakenews_bp.route("/answer", methods=["POST"])
def answer():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    rnd, choice = data.get("round"), data.get("choice")
    if choice not in (0,1) or isinstance(choice, bool) or not isinstance(rnd, int) or isinstance(rnd, bool):
        return jsonify({"error": "Send a round number and a choice of 0 or 1"}), 400

    with closing(get_db()) as db:
        game_id, rows = current_game(db)
        if not game_id:
            return jsonify({"error": "No game in progress"}), 409
        current = next((r for r in rows if r["choice"] is None), None)
        if current is None or current["round"] != rnd:
            return jsonify({"error": "That round isn't the one being played"}), 409
        with db:
            cur = db.execute("UPDATE fakenews_rounds SET choice = ?, correct = ? "
                             "WHERE game_id = ? AND round = ? AND choice is NULL",
                             (choice, int(choice == current["real_side"]), game_id, rnd))
        if cur.rowcount == 0:
            return jsonify({"error": "That round was already answered"}), 409
        rows = round_rows(db, game_id)
        record_play_if_first_today(db,rows)
        st = public_state(rows)
        return jsonify({"result": reveal(rows[rnd]), "score": st["score"], "done": st["done"]})