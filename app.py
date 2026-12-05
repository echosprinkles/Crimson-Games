import os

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

from crillion import crillion_bp
from yardle import yardle_bp
from crimnections import crimnections_bp
import crimson_scraper
from fakenews import fakenews_bp, load_fakes

app.register_blueprint(crillion_bp)
app.register_blueprint(yardle_bp)
app.register_blueprint(crimnections_bp)
app.register_blueprint(fakenews_bp)

init_db(app)

# Fake News Crimson
load_fakes(app.config["DATABASE"])
crimson_scraper.start_watcher(app.config["DATABASE"])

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
