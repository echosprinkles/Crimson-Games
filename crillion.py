#we wrote the framework and had claude look over it
#crillion.py is our crillion game

import json
import os
import random
import re
import sqlite3
import time
import unicodedata
import uuid
from contextlib import closing
from datetime import date
from difflib import get_close_matches

from flask import Blueprint, current_app, g, jsonify, render_template, request, session

from yardle import DEFAULT_DATABASE, today # shared Easter-time "today" (resets at midnight ET)

#global variables for start date, name, how long user has for game, ect

GAME = "crillion"   # value stored in plays.game
START_DATE = date(2026, 12, 1) # day 0 of the prompt schedule
DAILY_MIX = [("easy", 3), ("medium", 2), ("hard", 1)]
PROMPTS_PER_DAY = sum(k for _, k in DAILY_MIX) # 6
DIFFICULTIES = ("easy", "medium", "hard")

#seconds per prompt
TIME_LIMIT = 25 
GRACE = 2

#how similar word needs to be to accept a misspelling
TYPO_CUTOFF = 0.85  

#rarity tiers points and symbol for each tier (symbol was created by claude)
TIERS = {
    # keys are stored in the database and the prompt file, so they stay the same
    # even when a display name changes ("concentrator" shows as Senior, etc)
    "tourist":      {"name": "Tourist",           "points": 10,  "emoji": "◔"},
    "first_year":   {"name": "First Year",        "points": 30,  "emoji": "◑"},
    "concentrator": {"name": "Senior",            "points": 60,  "emoji": "◕"},
    "thesis":       {"name": "Teaching Fellow",   "points": 85,  "emoji": "●"},
    "professor":    {"name": "Tenured Professor", "points": 125, "emoji": "◉"},
    "crillion":     {"name": "One in a Crillion", "points": 200, "emoji": "✦"},
}

#as answers get rarer, and a star for One in a Crillion the page draws its own badges
MISS_EMOJI = "○" # wrong answer or out of time: 0 points (the symbol was created by claude)
MAX_SCORE = PROMPTS_PER_DAY * TIERS["crillion"]["points"]

#live scoring
#with fewer than this many accepted answers for a prompt
#data to measure rarity so the hand-picked seed_tier is used instead
LIVE_MIN_RESPONSES = 20

#share = (earlier players who gave this answer) / (all ealier accepted answers)
#checked top to bottom; the first threshold the share reaches wins
TIER_THRESHOLDS = [
    (0.20, "tourist"), # 20% or more gave it: the answer everyone gives
    (0.08, "first_year"), # 8% to 20%
    (0.03, "concentrator"), # 3% to 8%
    (0.01, "thesis"), # 1% to 3%: Teaching Fellow
]
#under 1% (but someone has said it before) is Tenured Professor
#("One is a Crillion" is handled seperately: nobody has given it before)

#guests get a random id in a cookie so their answers still count
GUEST_COOKIE = "crillion_guest"
GUEST_COOKIE_AGE = 60 * 60 * 24 * 365 * 2 # 2 years, in seconds

#where the questions file lives
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROMPTS_FILE = os.path.join(BASE_DIR, "data", "crillion_prompts.json")

#we used claude for the following global variables and function
#apostrophes and periods disappear: "J.P." -> "jp"
_DELETE = re.compile(r"['’.]")
#any other punctuation becomes a space
_TO_SPACE = re.compile(r"[^a-z0-9]+")   
_SPACES = re.compile(r"\s+")


#makes different spellings of the same answer look the same
def normalize(text):
    """make two spellings of the same answer compare equal
    "  The Annenberg-Hall!! " -> "annenberg hall"
    "Café Pamplona"           -> "cafe pamplona"
    "Pinocchio's"             -> "pinocchios"
    "Kendall/MIT"             -> "kendall mit"
    "Ben & Jerry's"           -> "ben and jerrys"

    steps: strip accents, lowercase, "&" -> "and", delete apostrophes and
    periods, turn other punctuation into spaces, collapse spaces, trim, and
    drop a leading "the"
    """
    if not isinstance(text, str):
        return ""
    # nfkd splits "é" into "e" plus an accent mark; then the accent marks are dropped
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower().replace("&", " and ").replace("+", " plus ").replace("#", " sharp ")  # "C++" != "C#" != "C"
    text = _DELETE.sub("", text)
    text = _TO_SPACE.sub(" ", text)
    text = _SPACES.sub(" ", text).strip()
    if text.startswith("the "):
        text = text[4:]
    return text

#finds which accepted answer the player meant, allowing small typos
#gives back None if it isn't on the list
def match_answer(text, alias_map):
    key = normalize(text)
    if not key:
        return None
    if key in alias_map:
        return alias_map[key]
    close = get_close_matches(key, list(alias_map), n=1, cutoff=TYPO_CUTOFF)
    return alias_map[close[0]] if close else None

#works out how rare an answer is
#uses the hand-picked tier until enough people have played
def tier_for(seed_tier, same_count, total_count):
    if total_count < LIVE_MIN_RESPONSES:
        return seed_tier
    if same_count == 0:
        return "crillion"
    share = same_count / total_count
    for threshold, tier in TIER_THRESHOLDS:
        if share >= threshold:
            return tier
    return "professor"

#how many points a tier is worth (0 for a miss)
def points_for(tier):
    return TIERS[tier]["points"] if tier else 0

#daily schedule
#picks the 6 prompts for a day and it is the same for everyone and no repeats until every prompt has been used
def daily_prompt_ids(day, ids_by_difficulty):
    n = (day - START_DATE).days
    chosen = []
    for difficulty, k in DAILY_MIX:
        pool = sorted(ids_by_difficulty.get(difficulty, []))
        if len(pool) < k:
            raise ValueError(f"need at least {k} {difficulty} prompts, have {len(pool)}")
        position, picked = n * k, 0
        while picked < k:
            cycle, index = divmod(position, len(pool))
            order = pool[:]
            random.Random(f"crillion-{difficulty}-{cycle}").shuffle(order)
            position += 1
            if order[index] not in chosen:
                chosen.append(order[index])
                picked += 1
    return chosen

#validates the prompt pool and checks the questions file for mistakes and gives back a list of problems
def validate_pool (data):
    errors = []
    prompts = data.get("prompts") if isinstance(data, dict) else None
    if not isinstance(prompts, list) or not prompts:
        return ['the file needs a non-empty "prompts" list']
    seen_ids = set()
    for i, prompt in enumerate(prompts):
        pid = prompt.get("id")
        where = f"prompt {pid or '#' + str(i)}"
        if not pid:
            errors.append(f"{where}: missing id")
        elif pid in seen_ids:
            errors.append(f"{where}: duplicate id")
        seen_ids.add(pid)
        if not str(prompt.get("text", "")).strip():
            errors.append(f"{where}: missing text")
        if prompt.get("difficulty") not in DIFFICULTIES:
            errors.append(f"{where}: difficulty must be one of {DIFFICULTIES}")
        answers = prompt.get("answers")
        if not isinstance(answers, list) or not answers:
            errors.append(f"{where}: needs at least one answer")
            continue

        owner = {}
        for answer in answers:
            name = str(answer.get("name", "")).strip()
            if not name or not normalize(name):
                errors.append(f"{where}: an answer has no name")
                continue
            if answer.get("seed_tier") not in TIERS:
                errors.append(f"{where}: '{name}' has a missing or unknown seed_tier "
                              f"({answer.get('seed_tier')!r})")
            for alias in [name, *answer.get("aliases", [])]:
                key = normalize(alias)
                if not key:
                    errors.append(f"{where}: '{name}' has an empty alias")
                elif key in owner:
                    errors.append(f"{where}: '{alias}' (as '{key}') is a duplicate; "
                                  f"already used by '{owner[key]}'")
                else:
                    owner[key] = name

    for difficulty, k in DAILY_MIX:
        have = sum(1 for p in prompts if p.get("difficulty") == difficulty)
        if have < k:
            errors.append(f"need at least {k} {difficulty} prompts for one day, have {have}")
    return errors

#opens the database
def get_db():
    db = sqlite3.connect(current_app.config.get("DATABASE", DEFAULT_DATABASE))
    db.row_factory = sqlite3.Row
    return db

#the current time in seconds (used for the timer)
def now():
    return time.time()

#a short date like "Dec 6"
def date_label(day):
    return f"{day:%b} {day.day}"

#the prompts for a day, saved the first time so they never change
def get_schedule(db, day):
    key = day.isoformat()
    rows = db.execute("SELECT prompt_id FROM crillion_schedule WHERE date = ? ORDER BY slot", (key,)).fetchall()
    if len(rows) == PROMPTS_PER_DAY:
        return [r["prompt_id"] for r in rows]

    ids_by_difficulty = {d: [] for d in DIFFICULTIES}
    for r in db.execute("SELECT id, difficulty FROM crillion_prompts"):
        ids_by_difficulty[r["difficulty"]].append(r["id"])
    if not any(ids_by_difficulty.values()):
        raise RuntimeError("No Crillion prompts in the database. Run: python seed_crillion.py")

    ids = daily_prompt_ids(day, ids_by_difficulty)
    with db:
        db.executemany(
            "INSERT OR IGNORE INTO crillion_schedule (date, slot, prompt_id) VALUES (?, ?, ?)",
            [(key, slot, pid) for slot, pid in enumerate(ids)],
        )
    rows = db.execute("SELECT prompt_id FROM crillion_schedule WHERE date = ? ORDER BY slot", (key,)).fetchall()
    return [r["prompt_id"] for r in rows]

#every accepted spelling for a prompt, pointing to its answer
def alias_map_from_db(db,prompt_id):
    rows = db.execute("SELECT alias, canonical FROM crillion_aliases WHERE prompt_id = ?", (prompt_id,))
    return {r["alias"]: r["canonical"] for r in rows}

#the good version of an answer's name to show on screen
def display_name(db, prompt_id, canonical):
    """'Annenberg Hall' for canonical 'annenberg hall' (falls back to the canonical text)"""
    row = db.execute("SELECT display FROM crillion_answers WHERE prompt_id = ? AND canonical = ?",
                     (prompt_id, canonical)).fetchone()
    return row["display"] if row else canonical


_GUEST_ID = re.compile(r"^[0-9a-f]{32}$")

#who is playing
def current_player_id():
    if session.get("user_id"):
        return f"u:{session['user_id']}"
    guest = request.cookies.get(GUEST_COOKIE, "")
    if not _GUEST_ID.match(guest):
        guest = g.get("new_guest_id") or uuid.uuid4().hex
        g.new_guest_id = guest
    return f"g:{guest}"

#a player's progress for today
def load_progress(db, day, player):
    """today's response rows for this player, after timing out any expired prompt

    a row is created when a prompt is SERVED (its clock starts) and filled in
    when it's answered if the player closed the tab or the time ran out, the
    unanswered row is finished here as a timeout worth 0
    """
    key = day.isoformat()
    rows = db.execute("SELECT * FROM crillion_responses WHERE date = ? AND player_id = ? ORDER BY slot",
                      (key, player)).fetchall()
    expired = [r["id"] for r in rows
               if r["answered_at"] is None and now() - r["served_at"] > TIME_LIMIT + GRACE]
    if expired:
        with db:
            for rid in expired:
                db.execute("UPDATE crillion_responses SET answered_at = served_at + ?, outcome = 'timeout', "
                           "points = 0 WHERE id = ? AND answered_at IS NULL", (TIME_LIMIT, rid))
        rows = db.execute("SELECT * FROM crillion_responses WHERE date = ? AND player_id = ? ORDER BY slot",
                          (key, player)).fetchall()
    return rows

#the prompt that's running right now, if there is one
def active_row(rows):
    return next((r for r in rows if r["answered_at"] is None), None)

#how many prompts have been answered or timed out
def finished_count(rows):
    return sum(1 for r in rows if r["answered_at"] is not None)

def prompt_payload(db, row):
    """what the browser needs to show a running prompt: never the answers, of course"""
    prompt = db.execute("SELECT text, difficulty FROM crillion_prompts WHERE id = ?", (row["prompt_id"],)).fetchone()
    return {
        "slot": row["slot"],
        "text": prompt["text"],
        "difficulty": prompt["difficulty"],
        "secondsLeft": max(0.0, round(TIME_LIMIT - (now() - row["served_at"]), 2)),
        "timeLimit": TIME_LIMIT,
    }

#saves the day's total to the leaderboard once all 6 are done
def record_play_if_done(db, day, rows):
    if not session.get("user_id") or finished_count(rows) < PROMPTS_PER_DAY:
        return
    total = sum(r["points"] or 0 for r in rows)
    try:
        with db:
            db.execute("INSERT OR IGNORE INTO plays (user_id, game, date, result, num_guesses, score) "
                       "VALUES (?, ?, ?, 'complete', ?, ?)",
                       (session["user_id"], GAME, day.isoformat(), PROMPTS_PER_DAY, total))
    except sqlite3.Error as e:  # eg plays has no score column yet: run seed_crillion.py
        current_app.logger.warning("Crillion: could not save play: %s", e)


#a short summary of each finished prompt for the progress marks
def history(rows):
    return [{"slot": r["slot"], "outcome": r["outcome"], "tier": r["tier"], "points": r["points"] or 0}
            for r in rows if r["answered_at"] is not None]

crillion_bp = Blueprint("crillion", __name__, url_prefix="/crillion")

#after each crillion request, give new guests their id cookie
@crillion_bp.after_request
def set_guest_cookie(response):
    guest = g.get("new_guest_id")
    if guest:
        response.set_cookie(GUEST_COOKIE, guest, max_age=GUEST_COOKIE_AGE, httponly=True, samesite="Lax")
    return response

#the crillion page itself
@crillion_bp.route("/")
def index():
    tiers = [dict(key=k, **v) for k, v in TIERS.items()]
    return render_template("crillion/index.html", tiers=tiers, time_limit=TIME_LIMIT,
                           prompts_per_day=PROMPTS_PER_DAY, max_score=MAX_SCORE, miss_emoji=MISS_EMOJI)

#today's progress (crillion.js asks for this when the page opens)
#if a prompt was running, it comes back with the time left
@crillion_bp.route("/state")
def state():
    day, player = today(), current_player_id()
    with closing(get_db()) as db:
        get_schedule(db, day)
        rows = load_progress(db, day, player)
        record_play_if_done(db, day, rows)
        active = active_row(rows)
        return jsonify({
            "dateLabel": date_label(day),
            "total": sum(r["points"] or 0 for r in rows),
            "maxScore": MAX_SCORE,
            "count": PROMPTS_PER_DAY,
            "slot": active["slot"] if active else len(rows),
            "done": finished_count(rows) >= PROMPTS_PER_DAY,
            "current": prompt_payload(db, active) if active else None,
            "history": history(rows),
        })

#starts the next prompt and records the start time on the server
#so pausing the browser can't stop the clock
@crillion_bp.route("/next", methods=["POST"])
def next_prompt():
    day, player = today(), current_player_id()
    with closing(get_db()) as db:
        ids = get_schedule(db, day)
        rows = load_progress(db, day, player)
        active = active_row(rows)
        if active:
            return jsonify(prompt_payload(db, active))
        slot = len(rows)
        if slot >= PROMPTS_PER_DAY:
            return jsonify({"error": "You've finished today's Crillion"}), 409
        with db:
            # UNIQUE(date, prompt_id, player_id) + OR IGNORE: a double-click can't create two rows
            db.execute("INSERT OR IGNORE INTO crillion_responses (date, prompt_id, player_id, slot, served_at) "
                       "VALUES (?, ?, ?, ?, ?)", (day.isoformat(), ids[slot], player, slot, now()))
        row = active_row(load_progress(db, day, player))
        return jsonify(prompt_payload(db, row))

#checks an answer, works out its tier and points, and saves it
@crillion_bp.route("/answer", methods=["POST"])
def answer():
    day, player = today(), current_player_id()
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    text = data.get("answer") if isinstance(data.get("answer"), str) else ""

    with closing(get_db()) as db:
        rows = load_progress(db, day, player)   # also times out a prompt that's past its time
        row = active_row(rows)
        if row is None or row["slot"] != data.get("slot"):
            # either no prompt is running, or this answer arrived after the time ran out
            expired = next((r for r in rows if r["slot"] == data.get("slot") and r["outcome"] == "timeout"), None)
            if expired is None:
                return jsonify({"error": "No prompt is waiting for an answer"}), 409
            row, late = expired, True
        else:
            late = now() - row["served_at"] > TIME_LIMIT + GRACE

        canonical = tier = rejected = None
        if late or not normalize(text):
            outcome, message = "timeout", ("Too late: time ran out." if normalize(text) else "Time's up!")
        else:
            canonical = match_answer(text, alias_map_from_db(db, row["prompt_id"]))
            if canonical is None:
                outcome, message, rejected = "rejected", "Not on our list.", text.strip()[:100]
            else:
                outcome = "accepted"
                # count EARLIER accepted answers to this prompt (all days), then pick the tier
                total = db.execute("SELECT COUNT(*) FROM crillion_responses WHERE prompt_id = ? "
                                   "AND outcome = 'accepted'", (row["prompt_id"],)).fetchone()[0]
                same = db.execute("SELECT COUNT(*) FROM crillion_responses WHERE prompt_id = ? "
                                  "AND outcome = 'accepted' AND canonical = ?",
                                  (row["prompt_id"], canonical)).fetchone()[0]
                seed = db.execute("SELECT seed_tier FROM crillion_answers WHERE prompt_id = ? AND canonical = ?",
                                  (row["prompt_id"], canonical)).fetchone()
                tier = tier_for(seed["seed_tier"] if seed else "concentrator", same, total)
                message = TIERS[tier]["name"] + "!"

        if row["answered_at"] is None:
            with db:
                # "AND answered_at IS NULL": if two answers race, only the first one counts
                cur = db.execute("UPDATE crillion_responses SET answered_at = ?, outcome = ?, canonical = ?, "
                                 "tier = ?, points = ?, rejected_text = ? WHERE id = ? AND answered_at IS NULL",
                                 (now(), outcome, canonical, tier, points_for(tier), rejected, row["id"]))
            if cur.rowcount == 0:
                return jsonify({"error": "That prompt was already answered"}), 409

        rows = load_progress(db, day, player)
        record_play_if_done(db, day, rows)
        return jsonify({
            "slot": row["slot"],
            "outcome": outcome,
            "display": display_name(db, row["prompt_id"], canonical) if canonical else None,
            "tier": tier,
            "tierName": TIERS[tier]["name"] if tier else None,
            "emoji": TIERS[tier]["emoji"] if tier else MISS_EMOJI,
            "points": points_for(tier),
            "message": message,
            "total": sum(r["points"] or 0 for r in rows),
            "done": finished_count(rows) >= PROMPTS_PER_DAY,
        })

#the end screen: each prompt, your answer and the most common answers
@crillion_bp.route("/results")
def results():
    day, player = today(), current_player_id()
    with closing(get_db()) as db:
        rows = load_progress(db, day, player)
        if finished_count(rows) < PROMPTS_PER_DAY:
            return jsonify({"error": f"Finish all {PROMPTS_PER_DAY} prompts first"}), 409
        items = []
        for r in rows:
            prompt = db.execute("SELECT text FROM crillion_prompts WHERE id = ?", (r["prompt_id"],)).fetchone()
            total = db.execute("SELECT COUNT(*) FROM crillion_responses WHERE prompt_id = ? AND outcome = 'accepted'",
                               (r["prompt_id"],)).fetchone()[0]
            top = db.execute("SELECT canonical, COUNT(*) AS n FROM crillion_responses WHERE prompt_id = ? "
                             "AND outcome = 'accepted' GROUP BY canonical ORDER BY n DESC, canonical LIMIT 3",
                             (r["prompt_id"],)).fetchall()
            items.append({
                "slot": r["slot"],
                "text": prompt["text"] if prompt else r["prompt_id"],
                "outcome": r["outcome"],
                "display": display_name(db, r["prompt_id"], r["canonical"]) if r["canonical"] else None,
                "yourText": r["rejected_text"],   # the player's own rejected text, shown only to them
                "tier": r["tier"],
                "tierName": TIERS[r["tier"]]["name"] if r["tier"] else None,
                "emoji": TIERS[r["tier"]]["emoji"] if r["tier"] else MISS_EMOJI,
                "points": r["points"] or 0,
                "top3": [{"display": display_name(db, r["prompt_id"], t["canonical"]),
                          "pct": round(100 * t["n"] / total) if total else 0} for t in top],
            })
        return jsonify({"dateLabel": date_label(day), "total": sum(i["points"] for i in items),
                        "maxScore": MAX_SCORE, "items": items})

#reads the questions file
def load_pool(path=PROMPTS_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)