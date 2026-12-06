from contextlib import closing

from flask import Blueprint, g, jsonify, render_template

from crillion import MAX_SCORE as CRILLION_MAX
from db import get_db

leaderboard_bp = Blueprint('leaderboard', __name__)

TOP_N = 10  # Number of top users to display on the leaderboard

SCORING = {
    "yardle": "CASE WHEN result = 'win' THEN 7 - num_guesses ELSE 0 END",
    # These games save their own point total in plays.score when the game ends.
    "crimnections": "COALESCE(score, 0)",
    "fakenews": "COALESCE(score, 0)",
    "crillion": "COALESCE(score, 0)",
}

BOARDS = [
    {"key": "yardle", "name": "Yardle", "crest": "yardlelogo.png", "tint": "#e8f1e4",
     "rule": "6 points for a 1-guess win, down to 1 for six-guesses"},
    {"key": "crimnections", "name": "Crimnections", "crest": "crimnectionslogo.png", "tint": "#ece8fb",
     "rule": "1 point per group found, plus 1 per unused mistake on a win"},
    {"key": "fakenews", "name": "Fake News Crimson", "crest": "fakenewslogo.png", "tint": "#fbe9e6",
     "rule": "1 point per real headline spotted (up to 5 a day)"},
    {"key": "crillion", "name": "Crillion", "crest": "crillionlogo.png", "tint": "#fbf2d9",
     "rule": f"Your daily Crillion points (up to {CRILLION_MAX:,} a day)"}
]

def top_players(db, game, limit=TOP_N):
    rows = db.execute(
        f"""
        SELECT u.id AS user_id, u.username, SUM({SCORING[game]}) AS score
        FROM plays p JOIN users u ON u.id = p.user_id
        WHERE p.game = ?
        GROUP BY u.id
        ORDER BY score DESC, u.username COLLATE NOCASE
        LIMIT ?
        """,
        (game, limit),
    ).fetchall()

    ranked, prev_score, rank = [], None, 0
    for i, row in enumerate(rows, start=1):
        if row["score"] != prev_score:
            rank = i
            prev_score = row["score"]
        ranked.append({"rank": rank, "username": row["username"], "score": row["score"], "user_id": row["user_id"]})
    return ranked

def all_boards():
    with closing(get_db()) as db:
        return [dict(b, players=top_players(db, b["key"])) for b in BOARDS]

@leaderboard_bp.route("/leaderboard")
def leaderboard():
    return render_template("leaderboard.html", boards=all_boards())

@leaderboard_bp.route("/leaderboard/data")
def leaderboard_data():
    me = g.user["id"] if g.user else None
    return jsonify({
        b["key"]: [{"rank": p["rank"], "username": p["username"], "score": p["score"], "me": p["user_id"] == me} for p in b["players"]]
        for b in all_boards()
    })