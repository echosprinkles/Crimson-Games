import os
import crimson_scraper
import fakenews

from flask import Flask, render_template

from auth import auth_bp
from db import init_db
from leaderboard import leaderboard_bp

app = Flask(__name__)
# Sessions and flash() need a secret key. Set SECRET_KEY in your environment for anything real.
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.config["DATABASE"] = os.path.join(app.instance_path, "crimson.db")

app.register_blueprint(auth_bp)
app.register_blueprint(leaderboard_bp)
app.register_blueprint(fakenews.fakenews_bp)

init_db(app)
fakenews.load_fakes(app.config["DATABASE"])

@app.before_request
def start_crimson_watcher():
    if not app.testing:
        crimson_scraper.start_watcher(app.config["DATABASE"])

from crillion import crillion_bp
from yardle import yardle_bp
from crimnections import crimnections_bp

app.register_blueprint(crillion_bp)
app.register_blueprint(yardle_bp)
app.register_blueprint(crimnections_bp)

init_db(app)

# The houses and logos used in the front page
HOUSES = ["pforzheimer", "harvard", "lowell", "crillionlogo", "quincy", "yardlelogo",
          "currier", "mather", "crimnectionslogo", "fakenewslogo"]

GAMES = [
    {"name": "Yardle", "url": "/yardle/", "crest": "yardlelogo.png",
     "desc": "Guess the 5-letter Harvard word with 6 chances."},
    {"name": "Crimnections", "url": "/crimnections", "crest": "crimnectionslogo.png",
     "desc": "Group Harvard words that share a common thread."},
    {"name": "Fake News Crimson", "url": "/fakenews", "crest": "fakenewslogo.png",
     "desc": "Tell the real headlines from the fake ones."},
    {"name": "Crillion", "url": "/crillion", "crest": "crillionlogo.png",
     "desc": "Answer Harvard trivia questions to earn points and cross the Charles River."},
]

@app.route("/")
def home():
    return render_template("index.html", games=GAMES, houses=HOUSES)
