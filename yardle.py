#we wrote the framework and had claude look over it
#yardle.py is the harvard version of wordle
#this file picks the word of the day, checks guesses, colors the letters and saves results


import os
import re
import sqlite3
from collections import Counter
from contextlib import closing

#needed for dates and time zones
from datetime import date, datetime
from zoneinfo import ZoneInfo

#flask tools
from flask import Blueprint, current_app, jsonify, render_template, request, session

#global variables
#the name saved in the plays table for the leaderboard
GAME = "yardle"
#in the game we wanted it to be 5 letters per word and for there to be 6 guesses per game (same as wordle)
WORD_LENGTH = 5
MAX_GUESSES = 6
#the puzzle changes at midnight (in cambridge time)
EASTERN = ZoneInfo("America/New_York")
#the day of puzzle #1
START_DATE = date(2026, 12, 1)

#colors we chose
GREEN, YELLOW, GRAY = "green", "yellow", "gray"

#folder locations
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DEFAULT_DATABASE = os.path.join(BASE_DIR, "crimson.db")

#exactly five letters A-Z
WORD_PATTERN = re.compile(r"^[A-Z]{5}$")

#word lists (loaded once)
#reads a word file into a list and skips the blank lines and the lines start with #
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

#the possible answers (and we made it so that there are only real 5-letter words with no repeats)
ANSWERS = []
for _word in load_words(os.path.join(DATA_DIR, "answers.txt")):
    if WORD_PATTERN.match(_word) and _word not in ANSWERS:
        ANSWERS.append(_word)

#every word players are allowed to guess
GUESSES = load_words(os.path.join(DATA_DIR, "guesses.txt"))

#answers plus guesses in one set so checking a word is fast
VALID_WORDS = set(ANSWERS) | {w for w in GUESSES if WORD_PATTERN.match(w)}

#the below section is for dates and puzzle numbers

#today's date in cambridge time (the other games use this too)
#used claude to learn how to implement time zones
def today(now=None):
    if now is None:
        now = datetime.now(EASTERN)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=EASTERN)
    return now.astimezone(EASTERN).date()

#which puzzle number a day is (dec 1 is #1, dec 2 is #2 and so on)
def puzzle_number(day):
    return (day - START_DATE).days + 1

#if no word was scheduled for a day it will cycle through the answer list instead
def fallback_answer(day, answers=None):
    answers = ANSWERS if answers is None else answers
    if not answers:
        raise RuntimeError("data/answers.txt has no valid answers")
    return answers[(day - START_DATE).days % len(answers)]

#opens the database
def get_db():
    path = current_app.config.get("DATABASE", DEFAULT_DATABASE)
    return sqlite3.connect(path)

#the word for a day from the yardle_answers table if seed_yardle.py scheduled one and if not it goes from the fallback list
def get_answer(day):
    try:
        with closing(get_db()) as db:
            row = db.execute(
                "SELECT word FROM yardle_answers WHERE date = ?", (day.isoformat(),)
            ).fetchone()
    except sqlite3.Error:
        # the table doesn't exist yet (seed_yardle.py hasn't been run) still playable
        row = None
    if row and WORD_PATTERN.match(row[0].upper()):
        return row[0].upper()
    return fallback_answer(day)

#saves a finished game to the plays table for the leaderboard
def save_play(user_id, day, result, num_guesses):
    try:
        with closing(get_db()) as db:
            with db:
                db.execute(
                    "INSERT OR IGNORE INTO plays (user_id, game, date, result, num_guesses) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (user_id, GAME, day.isoformat(), result, num_guesses),
                )
    except sqlite3.Error as e:
        #the game should still work
        current_app.logger.warning("Yardle: could not save play: %s", e)

#colors each letter of a guess green, yellow or gray
#done in two passes so repeated letters are colored correctly
def score(guess, answer):
    guess, answer = guess.upper(), answer.upper()
    #start with every letter gray
    colors = [GRAY] * WORD_LENGTH
    #how many of each answer letter are still unused
    remaining = Counter()

    #pass 1: greens, and count the answer letters left over
    for i in range(WORD_LENGTH):
        if guess[i] == answer[i]:
            colors[i] = GREEN
        else:
            remaining[answer[i]] += 1

    #pass 2: yellows, only while that letter's count is above zero
    for i in range(WORD_LENGTH):
        if colors[i] == GREEN:
            continue
        letter = guess[i]
        if remaining[letter] > 0:
            colors[i] = YELLOW
            remaining[letter] -= 1

    return colors

#checks a guess and it must be text with exactly 5 letters and a real word
#gives back the cleaned-up word or an error message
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

#won if the answer was guessed and lost after 6 guesses and otherwise still playing
def game_status(guesses, answer):
    if answer in guesses:
        return "won"
    if len(guesses) >= MAX_GUESSES:
        return "lost"
    return "playing"

#today's guesses from the session cookie (guesses from another day are ignored)
def load_guesses(day):
    saved = session.get("yardle")
    if not saved or saved.get("date") != day.isoformat():
        return []
    return list(saved.get("guesses", []))

#remembers today's guesses in the session cookie so a refresh doesn't lose them
def store_guesses(day, guesses, status):
    session["yardle"] = {"date": day.isoformat(), "guesses": guesses, "status": status}

#everything the browser needs to draw the board
#the answer is only sent once the game is over
def board_state(day, guesses, answer):
    status = game_status(guesses, answer)
    return {
        "puzzle": puzzle_number(day),
        "status": status,
        "guesses": [{"word": g, "colors": score(g, answer)} for g in guesses],
        "maxGuesses": MAX_GUESSES,
        "answer": answer if status != "playing" else None,
    }

#the bundle of yardle pages and every address starts with /yardle
yardle_bp = Blueprint("yardle", __name__, url_prefix="/yardle")

#the yardle page itself
@yardle_bp.route("/")
def index():
    return render_template("yardle/index.html", max_guesses=MAX_GUESSES, word_length=WORD_LENGTH)

#today's board as data (yardle.js asks for this when the page opens)
@yardle_bp.route("/state")
def state():
    day = today()
    return jsonify(board_state(day, load_guesses(day), get_answer(day)))

#yardle.js sends each guess here
@yardle_bp.route("/guess", methods=["POST"])
def guess():
    day = today()
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}

    # midnight check and if the page is showing yesterday's puzzle
    client_puzzle = data.get("puzzle")
    if client_puzzle is not None and client_puzzle != puzzle_number(day):
        return jsonify({"error": "A new Yardle is out! Reloading...", "stale": True}), 409

    answer = get_answer(day)
    guesses = load_guesses(day)

    #no more guesses once the game is won or lost
    if game_status(guesses, answer) != "playing":
        return jsonify({"error": "Today's game is already over"}), 409

    #reject guesses that are not a five letter word
    word, error = validate_guess(data.get("guess"), answer=answer)
    if error:
        return jsonify({"error": error}), 400

    #add the guess and save it
    guesses.append(word)
    status = game_status(guesses, answer)   # "won", "lost" (6th miss), or "playing"
    store_guesses(day, guesses, status)     # a finished game is marked as such in the session

    #logged-in players get the result (win or loss) saved when the game ends and guests just play
    if status != "playing" and session.get("user_id"):
        save_play(session["user_id"], day, "win" if status == "won" else "loss", len(guesses))

    #sends back the colors for this guess
    return jsonify({
        "word": word,
        "colors": score(word, answer),
        "status": status,
        "puzzle": puzzle_number(day),
        "answer": answer if status != "playing" else None,  # revealed only at the end
    })
