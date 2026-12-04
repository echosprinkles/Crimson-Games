import os
import sqlite3
from contextlib import closing

# The database lives in instance/ (already ignored by .gitignore)
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance", "crimson.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS plays (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    game        TEXT NOT NULL,          -- 'yardle', 'crimnections', 'fakenews', 'crillion'
    result      TEXT NOT NULL,          -- 'win' or 'loss'
    num_guesses INTEGER,                -- used by Yardle scoring
    played_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS plays_game_user ON plays (game, user_id);
"""


def get_db():
    """Open a new connection. Callers wrap it in closing(...) so it gets closed."""
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db():
    """Create the database file and tables if they don't exist yet."""
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    with closing(get_db()) as db:
        db.executescript(SCHEMA)
