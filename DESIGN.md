# Crimson Games: Design

Crimson Games is a Flask web app with four daily Harvard games (Yardle, Crimnections, Crillion and Fake News Crimson), user accounts, and a Leaderboard that everyone shares. This document explains how our code is organized and why we made the choices we did.

## Overview

```
(Note: used claude to format this diagram)
                         Browser
     (Jinja page + one JavaScript file per game, talking JSON)
                            │
                            ▼
  app.py ── creates the Flask app, registers every blueprint, serves "/"
     │
     ├── auth.py          auth_bp          /register  /login  /logout
     ├── leaderboard.py   leaderboard_bp   /leaderboard  /leaderboard/data
     ├── yardle.py        yardle_bp        /yardle/  /yardle/state  /yardle/guess
     ├── crimnections.py  crimnections_bp  /crimnections/  .../state  .../guess
     ├── crillion.py      crillion_bp      /crillion/  .../state  .../next  .../answer  .../results
     └── fakenews.py      fakenews_bp      /fakenews/  .../state  .../new  .../answer
                            │                       ▲
                            ▼                       │ background thread
               instance/crimson.db (SQLite)   crimson_scraper.py ◄── thecrimson.com
                            ▲
       schema_*.sql, seed_crillion.py, seed_yardle.py, data/*.txt, data/*.json
```

`app.py` is where everything starts. It creates the Flask app, tells it to use the database at `instance/crimson.db`, and registers a blueprint for each part of the site. A blueprint is basically a group of routes that lives in its own file, which let the two of us work on different games at the same time without getting in each other's way. `app.py` also has the home page route `/`. The game cards on the home page come from a list called `GAMES`, and the crests that float around at the top come from a list called `HOUSES`.

`db.py` has two functions. `get_db()` opens a connection to the database, and `init_db()` runs all of our `schema_*.sql` files when the app starts so every table exists. Since every table is created with `CREATE TABLE IF NOT EXISTS`, it's fine to run these files every time the server starts.

`auth.py` handles registering, logging in and logging out. When someone registers, we check that their username, email and password follow our rules, then save the user in the `users` table with a hashed password instead of the real one. You can log in with either your username or your email. Before every request, `load_user()` looks up who is logged in and stores them in `g.user`, which is how the top bar knows to say "Hi" with your username.

`leaderboard.py` builds the Leaderboard. Every game saves a row to one shared table, `plays`, when a logged-in player finishes. The Leaderboard adds up each player's points from that table for each game and shows the top 10. The page also asks the server for new scores every 15 seconds, so it updates without having to reload.

Each game has its own Python file (`yardle.py`, `crimnections.py`, `crillion.py` and `fakenews.py`) along with its own HTML template in `templates/` and its own CSS and JavaScript in `static/`. All four work in a similar way. The HTML page loads without any answers in it. The JavaScript then asks a `/state` route for the current board, and every move (a guess, an answer, a pick) is sent to the server with a POST request. The server checks the move and sends back only what the player is allowed to see.

`crimson_scraper.py` collects real headlines for Fake News Crimson. It reads thecrimson.com, finds article links, and saves each article's title, photo and summary to the database. It runs in the background while the app is up and checks for new articles every 10 minutes.

There are also a few setup files. `seed_crillion.py` loads the Crillion questions from `data/crillion_prompts.json` into the database, and `seed_yardle.py` checks the Yardle word list. The `data/` folder holds the Yardle words, the Crillion questions and the fake headlines.

Everything is stored in one SQLite database. The most important table is `plays`, which has one row for each player, game and day. Because it has a `UNIQUE (user_id, game, date)` rule, a player can only score once per game per day, and the Leaderboard only ever has to read this one table. Each game also has its own tables for its content, like `crimnections_groups` for the Crimnections puzzles, `crillion_prompts` and `crillion_answers` for Crillion, and `fakenews_articles` and `fakenews_fakes` for Fake News.

## Key design decisions

### The home page

We wanted the home page to look like a newspaper's daily games page, but for Harvard. Each game got its own logo, and the home page shows them as big cards with a short description and a Play button. At the top we mixed the game logos with real House crests (Pforzheimer, Lowell, Quincy, Currier, Mather and Harvard) that float around the screen. All of the pages use the same Harvard crimson color and the same two fonts, and every page is built on `layout.html`, so the top bar and footer look the same everywhere.

We thought about just having a simple list of links to each game, or using Bootstrap to style the site. We went with our own CSS because we wanted it to actually feel like a newspaper and not a generic template. We also made the game cards come from a list in `app.py`, so adding another game later would only take one more line. The downside was that writing all of our own CSS took a long time, and the stylesheets got pretty long.

### Yardle

Our first idea was to make the correct letters turn crimson so they would match the color theme of the rest of the site. When we tried it, the red tiles looked like they were telling you that you were wrong, which is the opposite of a correct letter. So we went with green for the right letter in the right spot, gold for a letter in the wrong spot, and gray for letters that aren't in the word, and kept crimson for things like the header and buttons. We also designed a Yardle logo to match the other games.

We also decided to keep the answer on the server. The answer is never put in the page or the JavaScript. When you guess, the guess is sent to `/yardle/guess`, and the `score()` function in `yardle.py` works out the colors and sends back only those colors. It would have been simpler to check guesses in JavaScript, but then anyone could open the browser's developer tools and find the answer. The tradeoff is that every guess has to go to the server and back.

### Crimnections

We stored the Crimnections puzzles in SQL. `crimnections_puzzles` has each puzzle's id and title, and `crimnections_groups` has one row for each group, with the puzzle it belongs to, its difficulty level (1 to 4), its category name, and its four words in the columns `word1` to `word4`. Since every group always has exactly four words, four columns worked well. Each day, `load_puzzle()` picks the next puzzle based on the date, so everyone gets the same one, and the puzzles cycle through all 40.

We could have put the puzzles in a JSON file like we did for Crillion. We chose SQL because the puzzles load automatically when the app starts, so there's no extra setup step, and adding a new puzzle is just adding a few more rows.

The tradeoff is with difficulty. We decided which group in each puzzle is Freshman, Sophomore, Junior or Senior ourselves, based on what we thought was hardest. Since it's our opinion and not based on how people actually play, the levels might not always be accurate. A "Senior" group could turn out to be easier for most players than the "Junior" one.

### Crillion

Crillion needed a big list of questions and a list of correct answers for each one. We wrote them in `data/crillion_prompts.json` and load them into SQL with `seed_crillion.py`. Each answer also has a list of other ways to spell it, so "Lev", "Leverett" and "Leverett House" all count. Before comparing, `normalize()` makes everything lowercase and removes punctuation and accents, and small typos are still accepted, so you don't have to spell everything perfectly.

Points depend on how rare your answer is. At first, we decide how rare each answer is ourselves. After 20 people have answered a question, the game switches to using real data, and an answer that fewer people gave is worth more. An answer that no one has given before is worth the most, 200 points. We also check the 25-second timer on the server, not just in the browser, so refreshing the page doesn't give you more time.

The biggest tradeoff is that our answer list can't include every possible right answer. Even with over 125 questions and more than 4,000 answers, someone could give a correct answer we didn't think of, and the game would say it isn't on our list.

We also wanted Crillion to feel more intense, so we turned it into a deep-sea dive and added sound. The sounds, like a ticking clock, are made in JavaScript with the Web Audio API instead of using audio files. Browsers don't allow sound until you click something, so the sound starts after your first click, and there is a button to turn it off.

### Fake News Crimson

For Fake News Crimson, we needed both real headlines and fake ones. The real headlines come from `crimson_scraper.py`, which collects them from thecrimson.com and saves them in `fakenews_articles`. We wrote the fake headlines ourselves and put them in `data/fakenews_fakes.json`, sorted by section (News, Opinion, Arts, Sports, Magazine and Metro). They are loaded into the `fakenews_fakes` table every time the app starts.

When a game starts, `pick_rounds()` picks five real articles and, for each one, a fake headline from the same section. We match the sections on purpose, because if the real one was always from Sports and the fake from News, players could guess right just from the label. It also avoids fakes you saw in your last three games and randomly decides whether the real headline goes on the left or the right. Like in Yardle, the answer for each round stays on the server until you pick.

We chose to scrape real headlines instead of saving a fixed list of real headlines ourselves so that the game always has new stories. The tradeoff is that the game depends on thecrimson.com. If the site is down or changes how its pages are built, we can't get new headlines, and when the app is first started it takes about a minute to collect enough of them to play.

### Logging in and out

We stored user accounts in SQL in the `users` table, so when someone comes back and logs in again, the site remembers them. We were careful with passwords. They have to be at least 8 characters and typed twice, and we only store a hashed version of each one using `generate_password_hash()`. Usernames and emails are marked `UNIQUE` in the table, so two people can't sign up with the same name.

We considered requiring an account to play, but decided that you shouldn't need one for any game. We didn't want people to have to sign up just to try a puzzle that takes a minute. If you aren't logged in, your progress is saved in your browser's session, and logging in just adds your scores to the Leaderboard. The downside is that if you play as a guest, your progress doesn't carry over to another device. We also don't have a "forgot password" option, because that would need a way to send emails.

## A challenge we overcame

The hardest problem we ran into was the Leaderboard. When we tested it, each of us could only see our own test accounts. Games one of us played never showed up on the other person's Leaderboard, and our friends couldn't use the site at all, because it only ran on whichever laptop had `flask run` going.

It took us a while to figure out why. The Leaderboard reads from the `plays` table, and that table lives in `instance/crimson.db`, a file on each person's computer. The `instance` folder isn't shared through GitHub, so each of us had our own separate database. Our Leaderboard code was working fine, but it could only ever show the people using that one computer.

To fix this, we put the site online with PythonAnywhere at https://emilychosayegh2030lolage.pythonanywhere.com/, so that everyone plays on the same server and saves to the same database. Getting it working there took a few more fixes. On the new server, the Crillion tables didn't exist yet, so we added `schema_crillion.sql` to the list of files that `init_db()` runs when the app starts. We found that `app.py` was calling `init_db()` twice, so we removed the extra call. We also noticed that the Leaderboard was only giving 1 point for a win in Crimnections, Fake News and Crillion, which didn't match how those games actually score, so we changed it to add up each game's real score instead. Last, we made the Leaderboard page refresh itself when you come back to it with the Back button, since the browser was sometimes showing an old copy. Now everyone who plays on the website shows up on the same Leaderboard.

## Looking back

If we started over, we would put the site online much earlier. A lot of our trouble with the Leaderboard came from building everything around a database on our own laptops, and we would have found that problem much sooner if we had been testing on PythonAnywhere from the start.

With more time, the main thing we would add is a group game mode where you can play with your friends. Everyone would join the same room, play the same puzzle at the same time, and see how the others are doing. This would be especially fun for Crillion, since you could see right away if your friends gave the same answers as you. We would also like to add stats like streaks and win percentages, a "forgot password" option, and a way for players to suggest answers that Crillion should accept.

## AI disclosure

We used Claude for several parts of this project, and ChatGPT's image generation to make our game logos.

We used Claude to help with the overall look of our site, meaning the HTML and CSS. We described what we wanted (a Harvard version of a newspaper games page, and a tense deep-sea dive for Crillion) and asked it for HTML and CSS. We didn't use what it gave us as-is. We changed the colors, spacing and layout until it fit our logos and pages. The stylesheets and the Crillion page start with a comment saying they were generated with the help of Claude and then modified.

We also used Claude to learn how to put our site on PythonAnywhere so that everyone would share one Leaderboard. It explained the steps, and we used that to make the changes described in the challenge section above.

Our games need a lot of words in the wordbank, more than we could think of alone or with our friends, so we used Claude to build up our databases. We asked it to add more Yardle words, write more Crimnections puzzles with tricky words that seem to fit two groups, write more fake headlines that sound believable, and add new Crillion questions with lists of answers. Yardle went from 171 to 417 answers, Crimnections from 10 to 40 puzzles, the fake headlines from 165 to 392, and Crillion to 129 questions. We kept most of it, but we took out Yardle words we didn't want as an answer. Since these came from Claude and weren't checked against other sources, the Harvard facts in the Crillion answer lists are the part we're least sure about.

We also used Claude for a couple of specific functions (such as implementing a time zone) that we did not learn in class or if there was an error breaking our code and we couldn't find the bug we asked claude for help.

We also used Claude to help format our README and DESIGN after we wrote it ourselves. We labelled the files where Claude was used with a comment at the top.