CREATE TABLE IF NOT EXISTS crillion_prompts (
    id TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    needs_review INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS crillion_answers (
    prompt_id TEXT NOT NULL REFERENCES crillion_prompts(id),
    canonical TEXT NOT NULL,
    display TEXT NOT NULL,
    seed_tier TEXT NOT NULL,
    UNIQUE (prompt_id, canonical)
);

CREATE TABLE IF NOT EXISTS crillion_aliases (
    prompt_id TEXT NOT NULL REFERENCES crillion_prompts(id),
    alias TEXT NOT NULL,
    canonical TEXT NOT NULL,
    UNIQUE (prompt_id, alias)
);

CREATE TABLE IF NOT EXISTS crillion_schedule (
    date TEXT NOT NULL,
    slot INTEGER NOT NULL,
    prompt_id TEXT NOT NULL REFERENCES crillion_prompts(id),
    PRIMARY KEY (date, slot)
);

CREATE TABLE IF NOT EXISTS crillion_responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    prompt_id TEXT NOT NULL REFERENCES crillion_prompts(id),
    player_id TEXT NOT NULL,
    slot INTEGER NOT NULL,
    served_at REAL NOT NULL,
    answered_at REAL,
    outcome TEXT,
    canonical TEXT,
    tier TEXT,
    points INTEGER,
    rejected_text TEXT,
    UNIQUE (date, prompt_id, player_id)
);
CREATE INDEX IF NOT EXISTS crillion_responses_prompts ON crillion_responses(prompt_id, outcome, canonical);

CREATE TABLE IF NOT EXISTS plays (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    game TEXT NOT NULL,
    date TEXT NOT NULL,
    result TEXT NOT NULL,
    num_guesses INTEGER NOT NULL,
    score INTEGER,
    UNIQUE(user_id, game, date)
);