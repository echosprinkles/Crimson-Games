#we wrote the framework and had claude look over it since we were taught by claude how to connect sql databases to flask
#db.py connects flask to the database

import os
import sqlite3
from contextlib import closing
from flask import current_app

#the following line was generated with the help of claude and then modified
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#the files that create all the tables
SCHEMA_FILES = ["schema_users.sql", "schema_crimnections.sql", "schema_yardle.sql", "schema_fakenews.sql",
                "schema_crillion.sql"]

#opens the database so other files can use it
def get_db():
    """open a new connection callers wrap it in closing(...) so it gets closed"""
    #open the database file
    db = sqlite3.connect(current_app.config["DATABASE"])
    #lets us use row["name"] instead of row[0]
    db.row_factory = sqlite3.Row
    #makes sure tables that point to each other stay correct
    db.execute("PRAGMA foreign_keys = ON")
    return db


#sets up the database when the site starts
def init_db(app):
    """create the database file and tables if they don't exist yet"""
    #makes the instance folder if it's missing
    #the following line was generated with the help of claude and then modified
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    with closing(sqlite3.connect(app.config["DATABASE"])) as db:
        #run each schema file to create any missing tables
        for name in SCHEMA_FILES:
            with open(os.path.join(BASE_DIR, name), encoding="utf-8") as f:
                db.executescript(f.read())
        #add the score and date columns if an older database doesn't have them
        columns = {row[1] for row in db.execute("PRAGMA table_info(plays)")}
        if "score" not in columns:
            db.execute("ALTER TABLE plays ADD COLUMN score INTEGER")
        if "date" not in columns:
            db.execute("ALTER TABLE plays ADD COLUMN date TEXT")
        #only one saved game per person, per game, per day
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS plays_one_per_day ON plays (user_id, game, date)")
        #save the changes
        db.commit()
