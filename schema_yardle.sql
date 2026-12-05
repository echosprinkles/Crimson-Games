CREATE TABLE IF NOT EXISTS yardle_answers(
    date TEXT PRIMARY KEY,
    word TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS plays(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    game TEXT NOT NULL,      -- 'yardle', ...
    date TEXT NOT NULL,   -- Eastern date, 'YYYY-MM-DD'
    result TEXT NOT NULL,    -- 'win' or 'loss'
    num_guesses INTEGER NOT NULL,
    score INTEGER,   -- used by Crillion (total out of 700); NULL for Yardle
    UNIQUE (user_id, game, date)
);

