#we wrote the framework and had claude look over it
#seed_crillion.py loads the crillion questions into the database

import argparse
import os
import sqlite3
import sys
from collections import Counter
from contextlib import closing

from crillion import DAILY_MIX, PROMPTS_FILE, load_pool, normalize, validate_pool
from yardle import DEFAULT_DATABASE

#the project folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#adds a score column to the plays table if an older database is missing it
def ensure_score_column(db):
    columns = [row[1] for row in db.execute("PRAGMA table_info(plays)")]
    if "score" not in columns:
        db.execute("ALTER TABLE plays ADD COLUMN score INTEGER")
        print("Added plays.score column.")

#replaces the questions in the database with the ones from the file
def load_into_db(db, prompts):
    with open(os.path.join(BASE_DIR, "schema_crillion.sql"), encoding="utf-8") as f:
        db.executescript(f.read())
    ensure_score_column(db)
    with db:  # one transaction: all or nothing
        db.execute("DELETE FROM crillion_aliases")
        db.execute("DELETE FROM crillion_answers")
        db.execute("DELETE FROM crillion_prompts")
        for p in prompts:
            db.execute("INSERT INTO crillion_prompts (id, text, difficulty, needs_review) VALUES (?, ?, ?, ?)",
                       (p["id"], p["text"], p["difficulty"], int(bool(p.get("needs_review")))))
            for a in p["answers"]:
                canonical = normalize(a["name"])
                db.execute("INSERT INTO crillion_answers (prompt_id, canonical, display, seed_tier) "
                           "VALUES (?, ?, ?, ?)", (p["id"], canonical, a["name"], a["seed_tier"]))
                for alias in [a["name"], *a.get("aliases", [])]:
                    db.execute("INSERT INTO crillion_aliases (prompt_id, alias, canonical) VALUES (?, ?, ?)",
                               (p["id"], normalize(alias), canonical))

#checks the questions file and prints a summary and then loads it
def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", default=DEFAULT_DATABASE, help="SQLite file (default: crimson.db)")
    parser.add_argument("--check", action="store_true", help="validate only")
    args = parser.parse_args()

    data = load_pool(PROMPTS_FILE)
    errors = validate_pool(data)
    for e in errors:
        print("ERROR:", e)
    if errors:
        sys.exit(f"{len(errors)} error(s); nothing loaded.")

    prompts = data["prompts"]
    counts = Counter(p["difficulty"] for p in prompts)
    print(f"OK: {len(prompts)} prompts {dict(counts)}, {sum(len(p['answers']) for p in prompts)} answers.")
    #how long until prompts start coming back (each difficulty cycles on its own)
    for difficulty, per_day in DAILY_MIX:
        print(f"  {difficulty}: {counts[difficulty]} prompts at {per_day}/day -> "
              f"repeats begin after ~{counts[difficulty] // per_day} days")
    review = [p["id"] for p in prompts if p.get("needs_review")]
    print(f"  {len(review)} prompts marked needs_review: {', '.join(review)}")
    if args.check:
        return

    with closing(sqlite3.connect(args.db)) as db:
        load_into_db(db, prompts)
    print(f"Loaded into {args.db}.")


if __name__ == "__main__":
    main()