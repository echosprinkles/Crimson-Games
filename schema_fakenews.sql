-- All the tables for Fake News Crimson --

-- Real Headlines from thecrimson.com --
CREATE TABLE IF NOT EXISTS fakenews_articles (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    url         TEXT NOT NULL UNIQUE,
    title       TEXT NOT NULL,
    section     TEXT,
    image_url   TEXT,
    description TEXT,
    published   TEXT,
    added_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP

);
CREATE INDEX IF NOT EXISTS fakenews_articles_published ON fakenews_articles (published);


-- Made up headlines --
CREATE TABLE IF NOT EXISTS fakenews_fakes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL UNIQUE,
    section     TEXT
);

-- One row per game started, id is random, so nobody can guess someone else's game --
CREATE TABLE IF NOT EXISTS fakenews_games (
    id          TEXT PRIMARY KEY,
    user_id     INTEGER REFERENCES users(id),
    started_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- The 5 roudns of a game - real_side (0 = left, 1 = right) neger leaves the server until that round is answered --
CREATE TABLE IF NOT EXISTS fakenews_rounds (
    game_id     TEXT NOT NULL REFERENCES fakenews_games(id),
    round       INTEGER NOT NULL,
    article_id  INTEGER NOT NULL REFERENCES fakenews_articles(id),
    fake_id     INTEGER NOT NULL REFERENCES fakenews_fakes(id),
    real_side   INTEGER NOT NULL,
    choice      INTEGER,
    correct     INTEGER,
    PRIMARY KEY (game_id, round)
);