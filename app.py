import os

from flask import Flask, render_template

app = Flask(__name__)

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