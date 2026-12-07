#we wrote the framework and had claude look over it
#seed_yardle.py checks the yardle answer list and schedules a word for each day

import argparse
import os
import random
import sqlite3
import sys
from contextlib import closing
from datetime import timedelta

from yardle import DATA_DIR, DEFAULT_DATABASE, START_DATE, VALID_WORDS, WORD_PATTERN, GUESSES, today

#the project folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#reads data/answers.txt and keeps only real five letter words with no repeats
#prints a warning for every line it skips
def check_answers(path):
    good, seen, warnings = [], {}, 0
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            word = line.strip().upper()
            if not word or word.startswith("#"):
                continue
            if not WORD_PATTERN.match(word):
                print(f"WARNING line {lineno}: {line.strip()!r} is not exactly 5 letters A-Z; skipped")
                warnings += 1
            elif word in seen:
                print(f"WARNING line {lineno}: {word} is a duplicate of line {seen[word]}; skipped")
                warnings += 1
            else:
                seen[word] = lineno
                good.append(word)
    return good, warnings

#checks the answers and then shuffles them and gives each day one word
def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", default=DEFAULT_DATABASE, help="SQLite file (default: crimson.db)")
    parser.add_argument("--schedule", action="store_true", help="assign answers to dates in yardle_answers")
    args = parser.parse_args()

    answers, warnings = check_answers(os.path.join(DATA_DIR, "answers.txt"))
    print(f"{len(answers)} valid answers, {warnings} warning(s).")
    if not GUESSES:
        print("WARNING: data/guesses.txt is missing or empty; only answers will be accepted as guesses.")
    if not answers:
        sys.exit("No valid answers; nothing to do.")

    with closing(sqlite3.connect(args.db)) as db:
        with open(os.path.join(BASE_DIR, "schema_yardle.sql"), encoding="utf-8") as f:
            db.executescript(f.read())
        if args.schedule:
            #never change a puzzle that's already live: start tomorrow if START_DATE has passed
            first = max(START_DATE, today() + timedelta(days=1))
            order = answers[:]
            random.shuffle(order)
            with db:
                for i, word in enumerate(order):
                    db.execute(
                        "INSERT OR IGNORE INTO yardle_answers (date, word) VALUES (?, ?)",
                        ((first + timedelta(days=i)).isoformat(), word),
                    )
            last = first + timedelta(days=len(answers) - 1)
            print(f"Scheduled answers (shuffled) for {first} through {last} (existing dates kept).")
        db.commit()
    print(f"Tables ready in {args.db}. {len(VALID_WORDS)} valid guesses loaded.")

if __name__ == "__main__":
    main()