#we wrote the framework and had claude look over it
#auth.py: accounts for the whole site: /register, /login and /logout
#also works out who is logged in before every page loads

#re checks text against patterns & closing closes connections & wraps keeps a function's name when we wrap it in login_required
import re
import sqlite3
from contextlib import closing
from functools import wraps

#flask tools
from flask import (Blueprint, flash, g, redirect, render_template, request, session, url_for)

#turns passwords into one-way hashes and checks them so real passwords are never stored
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db

auth_bp = Blueprint('auth', __name__)

#the shortest password we accept
MIN_PASSWORD = 8

#the following global variables were generated with the help of claude and then modified
#usernames are 3 to 20 letters, numbers or underscores
USERNAME_RE = re.compile(r'^[A-Za-z0-9_]{3,20}$')
#emails: something@something.something with no spaces
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

#runs before every request on the whole site
#if the session cookie has a user id, look that user up and put them in g.user so templates can say "hi, name" and pages can tell who is logged in
@auth_bp.before_app_request
def load_user():
    g.user = None
    user_id = session.get("user_id")
    if user_id is not None:
        with closing(get_db()) as db:
            g.user = db.execute("SELECT id, username, email FROM users WHERE id = ?", (user_id,)).fetchone()
        #if the account no longer exists, log the user out
        if g.user is None:
            session.pop("user_id", None)


#put @login_required above a page to make it members-only so that logged-out visitors are sent to the login page and brought back afterwards
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped

#the following function was generated with the help of claude and then modified
def safe_next(target):
    if target and target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return url_for("home")

#checks a sign-up form and returns a list of problems (an empty list means its good)
def validate_registration(username, email, password, confirm):
    errors = []
    if not USERNAME_RE.match(username):
        errors.append("Username must be 3-20 characters long and can only contain letters, numbers, and underscores.")
    if not EMAIL_RE.match(email):
        errors.append("Enter a valid email address.")
    if len(password) < MIN_PASSWORD:
        errors.append(f"Password must be at least {MIN_PASSWORD} characters long.")
    if password != confirm:
        errors.append("Passwords do not match.")
    return errors

#the sign-up page and GET shows the form and POST is the form being submitted
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    #if the user is already logged in
    if g.user:
        return redirect(url_for("home"))

    #what the form shows
    #it is empty at first or what they typed if there was an error
    form = {"username": "", "email": ""}
    if request.method == "POST":
        #read the form (emails are lowercased so "echosayegh@college.harvard.edu" and "eChosayegh@college.harvard.edu" are the same account)
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        form = {"username": username, "email": email}

        errors = validate_registration(username, email, password, confirm)
        if not errors:
            try:
                #save the new account with a hash of the password and never the password itself
                with closing(get_db()) as db:
                    with db:
                        cur = db.execute(
                            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                            (username, email, generate_password_hash(password, method="pbkdf2:sha256"))
                        )
                #log the new user in by remembering their id in the session
                session.pop("user_id", None)  # clear any existing session
                session["user_id"] = cur.lastrowid
                flash(f"Welcome to Crimson Games, {username}!")
                return redirect(safe_next(request.args.get("next")))
            #the database refuses a username or email that's already taken
            except sqlite3.IntegrityError as e:
                errors.append("That username is taken." if "username" in str(e) else "An account with that email already exists.")

        #show every problem as a red message and give the form back with what they typed
        #(400 tells the browser the request had a problem)
        for msg in errors:
            flash(msg, "error")
        return render_template("auth/register.html", form=form), 400

    #a normal visit: just show the empty form
    return render_template("auth/register.html", form=form)

#the log-in page where GET shows the form and POST is the form being submitted
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    #if the user is already logged in
    if g.user:
        return redirect(url_for("home"))

    #"identifier" is whatever they typed whether it is a username or an email
    identifier = ""
    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")

        #find the account by username or by (lowercased) email
        with closing(get_db()) as db:
            user = db.execute(
                "SELECT id, username, password_hash FROM users WHERE username = ? OR email = ?",
                (identifier, identifier.lower()),
            ).fetchone()

        #if the account exists and the password matches its hash, it will log them in
        if user and check_password_hash(user["password_hash"], password):
            session.pop("user_id", None)  # clear any existing session
            session["user_id"] = user["id"]
            flash(f"Welcome back, {user['username']}!")
            return redirect(safe_next(request.args.get("next")))

        #the same message for a wrong username or a wrong password,
        #(401 means "not logged in") and it flashes it to user
        flash("Invalid username or password.", "error")
        return render_template("auth/login.html", identifier=identifier), 401

    #evrerything is good
    return render_template("auth/login.html", identifier=identifier)

#log out and forget the user id in the session
@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    flash("You have been logged out.")
    return redirect(url_for("home"))
