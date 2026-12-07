#we wrote the framework and had claude look over it since we were taught by claude how to connect sql databases to flask
import os
import sqlite3
from contextlib import closing
from flask import current_app

# the database lives in instance/ (already ignored by .gitignore)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCHEMA_FILES = ["schema_users.sql", "schema_crimnections.sql", "schema_yardle.sql", "schema_fakenews.sql",
                "schema_crillion.sql"]

def get_db():
    """open a new connection callers wrap it in closing(...) so it gets closed"""
    db = sqlite3.connect(current_app.config["DATABASE"])
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db(app):
    """create the database file and tables if they don't exist yet"""
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    with closing(sqlite3.connect(app.config["DATABASE"])) as db:
        for name in SCHEMA_FILES:
            with open(os.path.join(BASE_DIR, name), encoding="utf-8") as f:
                db.executescript(f.read())
        columns = {row[1] for row in db.execute("PRAGMA table_info(plays)")}
        if "score" not in columns:
            db.execute("ALTER TABLE plays ADD COLUMN score INTEGER")
        if "date" not in columns:
            db.execute("ALTER TABLE plays ADD COLUMN date TEXT")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS plays_one_per_day ON plays (user_id, game, date)")
        db.commit()
