#we wrote the framework and had claude look over it
#leaderboard.py: the /leaderboard page
#adds up each player's points for every game from the plays table and shows the top 10

#closing makes sure a database connection is always closed when we're done with it
from contextlib import closing

#Blueprint bundles these pages, g holds the logged-in user, jsonify sends data, render_template fills in html
from flask import Blueprint, g, jsonify, render_template

#crillion's highest possible daily score, so the rule text below never goes out of date
from crillion import MAX_SCORE as CRILLION_MAX
from db import get_db

#the bundle of leaderboard pages, plugged into the app in app.py
leaderboard_bp = Blueprint('leaderboard', __name__)

#number of top users to display on the leaderboard
TOP_N = 10

#a piece of sql for each game that turns one row of plays into points
SCORING = {
    #yardle doesn't save a score, so it's worked out here: 7 minus guesses for a win
    #(1 guess = 6 points down to 6 guesses = 1 point) and 0 for a loss
    "yardle": "CASE WHEN result = 'win' THEN 7 - num_guesses ELSE 0 END",

    #these games save their own point total in plays.score when the game ends
    #COALESCE turns a missing score into 0
    "crimnections": "COALESCE(score, 0)",
    "fakenews": "COALESCE(score, 0)",
    "crillion": "COALESCE(score, 0)",
}

#one board per game on the page: key matches plays.game, then the title, logo,
#background color of the card and the scoring rule shown under the title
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

#the top players for one game, highest score first
def top_players(db, game, limit=TOP_N):
    #join each play to its user, add up that user's points for this game,
    #sort by score (ties in alphabetical order) and keep the top `limit`
    #the ? placeholders are filled in safely by sqlite, so nobody can sneak sql in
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

    #give out ranks so that ties share a rank: 1, 2, 2, 4
    #i counts rows from 1, and the rank only moves up to i when the score changes
    ranked, prev_score, rank = [], None, 0
    for i, row in enumerate(rows, start=1):
        if row["score"] != prev_score:
            rank = i
            prev_score = row["score"]
        ranked.append({"rank": rank, "username": row["username"], "score": row["score"], "user_id": row["user_id"]})
    return ranked

#every board from BOARDS with its top players added, using one database connection
def all_boards():
    with closing(get_db()) as db:
        return [dict(b, players=top_players(db, b["key"])) for b in BOARDS]

#the leaderboard page itself
@leaderboard_bp.route("/leaderboard")
def leaderboard():
    return render_template("leaderboard.html", boards=all_boards())

#the same rankings as json: the page's script asks for this every 15 seconds
#so new scores appear without reloading
@leaderboard_bp.route("/leaderboard/data")
def leaderboard_data():
    #the logged-in user's id (or None for guests), so their own row can be highlighted
    me = g.user["id"] if g.user else None
    #for each game: a list of rank, username, score and whether that row is you
    return jsonify({
        b["key"]: [{"rank": p["rank"], "username": p["username"], "score": p["score"], "me": p["user_id"] == me} for p in b["players"]]
        for b in all_boards()
    })