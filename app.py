#we wrote the framework and had claude look over it
#app.py is the starting point of our website
#flask runs this file (on pythonanywhere the wsgi file does "from app import app")

#os is built into python and we use it to read environment variables and build file paths
import os

#Flask creates the web app
from flask import Flask, render_template

#improting our own files
import crimson_scraper                       # collects real headlines from thecrimson.com for fake news
import fakenews                              # fake news crimson (its blueprint and fake-headline loader)
from auth import auth_bp                     # /login, /register and /logout
from crillion import crillion_bp             # crillion
from crimnections import crimnections_bp     # crimnections
from db import init_db                       # creates the database tables
from leaderboard import leaderboard_bp       # /leaderboard
from yardle import yardle_bp                 # yardle


#creates the web app
app = Flask(__name__)

#the following function (app.secret_key) was generated with the help of claude and then modified
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

#every part of the site reads and writes this one database file
app.config["DATABASE"] = os.path.join(app.instance_path, "crimson.db")

app.register_blueprint(auth_bp)                  # accounts (also loads the logged-in user before every request)
app.register_blueprint(leaderboard_bp)           # /leaderboard and /leaderboard/data
app.register_blueprint(yardle_bp)                # /yardle/...
app.register_blueprint(crimnections_bp)          # /crimnections/...
app.register_blueprint(fakenews.fakenews_bp)     # /fakenews/...
app.register_blueprint(crillion_bp)              # /crillion/...

#creates crimson.db and any missing tables (existing data is never deleted)
init_db(app)

#copy the made-up headlines from data/fakenews_fakes.json into the database
#this runs every time the app starts
fakenews.load_fakes(app.config["DATABASE"])

#the following function was generated with the help of claude and then modified
#we used claude so that we knew how to scrape article titles from the crimson and continuously update so that we don't have to handwrite it
#runs before every request and scrapes articles
@app.before_request
def start_crimson_watcher():
    if not app.testing:
        crimson_scraper.start_watcher(app.config["DATABASE"])


#house logos and game logos from static folder scattered across the top of the home page (in this specific order)
#each name matches an image in static/crests/
HOUSES = ["pforzheimer", "harvard", "lowell", "crillionlogo", "quincy", "yardlelogo",
          "currier", "mather", "crimnectionslogo", "fakenewslogo"]

#there is one card per game on the home page and its logo in static/crests/
GAMES = [
    {"name": "Yardle", "url": "/yardle/", "crest": "yardlelogo.png",
     "desc": "Guess the 5-letter Harvard word with 6 chances."},
    {"name": "Crimnections", "url": "/crimnections", "crest": "crimnectionslogo.png",
     "desc": "Group Harvard words that share a common thread."},
    {"name": "Fake News Crimson", "url": "/fakenews", "crest": "fakenewslogo.png",
     "desc": "Tell the real headlines from the fake ones."},
    {"name": "Crillion", "url": "/crillion", "crest": "crillionlogo.png",
     "desc": "Answer Harvard prompts and dive deeper with every rare answer."},
]

@app.route("/")
def home():
    return render_template("index.html", games=GAMES, houses=HOUSES)
