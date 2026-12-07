# Crimson Games

**By Lola Ge and Emily Cho-Sayegh**

**Play it online:** https://emilychosayegh2030lolage.pythonanywhere.com/

**Video:** https://youtu.be/5cy6jhN_hCw

Crimson Games is a website of four daily word and trivia games, all about Harvard. Each game is modeled on a kind of online game people already play every day, but every word, category, headline and question is about Harvard and Cambridge: the Houses, the Yard, the Charles, the dining halls, CS50, The Game and more. In Yardle, you guess a five-letter Harvard word in six tries, using green, yellow and gray tiles as hints. In Crimnections, you sort sixteen Harvard words into four hidden groups of four. In Crillion, you answer six timed Harvard prompts, and rarer correct answers earn more points. In Fake News Crimson, you read pairs of headlines and pick the one that really ran in The Harvard Crimson, which the site pulls live from thecrimson.com.

Yardle, Crimnections and Crillion each have one new puzzle a day, the same for everyone, and reset at midnight Eastern time. Fake News Crimson can be played as many times as you like. Anyone can play without an account. Players who have created an account and logged in get their results saved and compete on a shared Leaderboard. Crimson Games is for Harvard students, alumni and prospective students, and for anyone who enjoys a daily puzzle and knows their way around campus, or wants to learn it.

---

## Requirements

There are two ways to access Crimson Games.

### Option 1: Play online (nothing to install)

You don't need to install anything. The finished project is live at:

https://emilychosayegh2030lolage.pythonanywhere.com/

Anyone can open this link in a modern web browser (Chrome, Firefox, Safari or Edge, with JavaScript turned on) on a computer or phone and start playing straight away. This is the full, final version of Crimson Games. Players' accounts and scores are saved there, so the Leaderboard shows everyone who has played on the site.

### Option 2: Run our submitted code yourself with Flask (for example in VS Code)

If you'd like to run the project from the code we submitted, using Flask in VS Code or on cs50.dev, you'll need the following:

- **Python 3.9 or newer.** We built it with Python 3.9.6. It uses Python's built-in `zoneinfo` module, which was added in 3.9, so 3.8 and older will not work. To check your version, run `python3 --version`.
- **pip**, which comes with Python.
- **The Python packages in `requirements.txt`:** Flask 3.1, Werkzeug, Jinja2, python-dotenv and requests. You install these in Setup step 2.
- **An internet connection while the app runs.** Fake News Crimson downloads real headlines from https://www.thecrimson.com. The other three games work offline. Fonts load from Google Fonts, so without the internet the pages still work but use fallback fonts.
- **A modern web browser** with JavaScript turned on.

You don't need to install any database software (the app uses SQLite, which is built into Python, and creates its own database file), and you don't need any API keys or accounts.

The project runs on macOS, Linux, Windows and **cs50.dev**. On cs50.dev, Python and pip are already installed, so you can go straight to the Setup steps.

> **Heads-up about the Leaderboard:** when you run the project on your own computer, it starts with a brand-new, empty database. It doesn't connect to the live website, so the Leaderboard will only show accounts created and games played on your copy. None of the players or scores from the website will appear, and nothing you play locally will show up on the website. To see the real, shared Leaderboard, use Option 1.

---

## Setup

Before you start: you need Python 3.9 or newer (cs50.dev already has it) and an internet connection. Type each command below in VS Code's terminal, one line at a time, exactly as written. Press Enter after each line and wait for it to finish before typing the next one.

### Step 1: Unzip the project into its own folder

Drag `project.zip` into the VS Code file explorer, then run these four commands, one at a time:

```bash
mkdir crimson-games
```

```bash
unzip project.zip -d crimson-games
```

```bash
cd crimson-games
```

```bash
ls
```

**Check:** `ls` should list `app.py`, `requirements.txt`, `data`, `static` and `templates`.

If `ls` shows a single folder (for example `Crimson-Games`) instead of `app.py`, go into that folder and check again, replacing `Crimson-Games` with the folder name you see:

```bash
cd Crimson-Games
```

```bash
ls
```

Don't go on until `ls` shows `app.py`.

### Step 2: Install the Python packages

```bash
pip install -r requirements.txt
```

If `pip` isn't found, use this instead:

```bash
python3 -m pip install -r requirements.txt
```

### Step 3: Create the database and load the Crillion prompts

```bash
mkdir -p instance
```

```bash
python3 seed_crillion.py --db instance/crimson.db
```

**Check:** the output should end with:

```
Loaded into instance/crimson.db.
```

Type the command exactly as shown, including `--db instance/crimson.db`. Without it, Crillion will say there are no prompts.

Every other database table is created automatically when the app starts, and Fake News Crimson collects its headlines on its own within about a minute.

### Step 4: Start the app and open it in your browser

```bash
flask run --port 5020 --debug
```

A link like `http://127.0.0.1:5020` appears in the terminal. How you open it depends on where you're running VS Code:

- **On cs50.dev:** click **Open in Browser** on the pop-up that appears. If you miss it, open the **Ports** tab at the bottom of VS Code and click the globe icon next to the port number.
- **On your own computer:** copy the link into your browser's address bar and press Enter.

**Check:** you should see the Crimson Games home page with four game cards. Leave the terminal running while you play; the site stops when `flask run` stops.

---

## Configuration

Nothing needs to be configured, and there are no API keys. The settings that matter are already in the file `.flaskenv`, which Flask reads automatically:

```
FLASK_RUN_PORT=5020
FLASK_DEBUG=1
```

The command `flask run --port 5020 --debug` also sets both of these directly, so the app runs the same way even if `.flaskenv` is missing. Debug mode reloads the server when you edit code and shows detailed error pages.

---

## Running

Make sure you're in the project folder (the one where `ls` shows `app.py`), then run:

```bash
flask run --port 5020 --debug
```

You should see something like:

```
 * Debug mode: on
 * Running on http://127.0.0.1:5020
Press CTRL+C to quit
```

A link like `http://127.0.0.1:5020` appears in the terminal. On cs50.dev, click **Open in Browser** on the pop-up (or open the **Ports** tab and click the globe icon next to 5020). On your own computer, copy the link into your browser's address bar and press Enter.

Leave the terminal running while you play; the site only works while `flask run` is going. To stop the site, click in the terminal and press `Ctrl+C`.

Once it loads, you should see the Crimson Games home page:

- a crimson top bar with the Crimson Games logo and the links **Our Games**, **Leaderboard** and **Log In**,
- a big "Games" title over animated Harvard House crests,
- four game cards: **Yardle**, **Crimnections**, **Fake News Crimson** and **Crillion**.

If you'd rather not run it yourself, the same site is live at https://emilychosayegh2030lolage.pythonanywhere.com/.

---

## Using and Main Features

Here is a detailed description of what each game is about and what you should do to play it.

### Yardle: guess the secret word

Every day there is one secret five-letter word, the same for everyone, and you have six guesses to figure out what it is. The answer is always a Harvard or college-life word, such as ELIOT, PSETS, ROWER or BAGEL, but your guesses don't have to be about Harvard at all. Any real five-letter English word is allowed as a guess.

To make a guess, type a word on your keyboard or click the letters on the on-screen keyboard, then press Enter to lock it in. If the word you typed isn't a real word, the game will say "Not in word list" and let you try again without using up one of your guesses.

After you press Enter, each letter's tile changes color to give you a hint. A green tile means that letter is in the secret word and in exactly the right spot, so you should keep it where it is. A yellow tile means the letter is in the word but belongs in a different spot, so try it somewhere else next time. A gray tile means the letter isn't in the word at all, so you can stop using it. The on-screen keyboard changes color in the same way, which makes it easy to see which letters you've already ruled in or out. One detail to be aware of is that if you guess a word with a repeated letter but the answer only has that letter once, only one of the matching tiles will light up and the other will turn gray.

You win as soon as all five tiles in a row are green. If you use all six guesses without finding it, the answer is revealed. Either way, a results window appears with a Share button that copies a grid of colored squares to your clipboard. The grid shows how your game went without revealing any letters, so you can post it without spoiling the puzzle for friends. You can also close the page partway through and come back later, since your guesses are saved until the puzzle resets at midnight Eastern time.

### Crimnections: find the four hidden groups

In Crimnections you see sixteen Harvard words on the board, and your job is to sort them into four groups of four words that share something in common. For example, one group might be four Harvard Houses and another might be four things you'd find in the Yard. There is one puzzle per day.

The first time you visit, a How to play window opens; click **Let's play** to close it, and click the question mark button any time you want to see it again. To make a guess, click four words you think belong together. They will light up as you select them, and clicking a word a second time unselects it. When you have four words picked, press **Submit** or hit Enter.

If your four words form a real group, they join together into a colored bar that shows the name of the group, and they disappear from the board. If they don't form a group, you lose one of your four mistakes, which are shown as dots under the board. When three of your four words are right, the game tells you "One away…" so you know you only need to swap out a single word. If you accidentally submit the exact same four words twice, it won't cost you another mistake. The game ends either when you've found all four groups, which is a win, or when you've used up all four mistakes, at which point the groups you missed are revealed.

Each puzzle has one group at each of four difficulty levels, and each level has its own color. The yellow group, called Freshman, is the most obvious. The green group, Sophomore, is a little harder. The blue group, Junior, usually requires you to know the campus really well. The red group, Senior, is the most difficult of all.

Two buttons can help you along the way. **Shuffle** mixes up the order of the remaining words. **Deselect all** clears whatever words you currently have picked.

You earn one point for every group you find. If you solve the whole board, you also earn one bonus point for every mistake you didn't use, so a perfect game is worth eight points. At the end, a results window shows your score, a share grid and a countdown to the next puzzle.

### Crillion: give the rarest right answer

Crillion gives you six Harvard prompts, one at a time, such as "Name a Harvard library." Your goal is not just to give a correct answer but to give a correct answer that few other people would think of, because rarer answers are worth more points. The prompts are the same for everyone each day and get harder as you go: three easy, then two medium, then one hard.

Crillion is a dive into the deep sea. To begin, click **Begin descent**. A prompt appears along with a 25-second timer showing how much air you have left. Type a single answer and press Enter; you only get one try per prompt. As time runs out, water rises up the card and the edges of the screen darken. Under 10 seconds the timer turns amber, and in the last 5 seconds the screen pulses crimson with a heartbeat. Sound can be turned on or off with the button on the prompt card.

You don't need to worry about perfect spelling. The game ignores capital letters, punctuation, accents, a leading "The" and small typos, so "widener," "Widener Library" and "widner" are all accepted as the same answer. Common abbreviations work too, such as "HBS" for Harvard Business School.

Points depend on how rare your answer is:

| Tier | Points |
|---|---|
| Tourist (the answer almost everyone gives) | 10 |
| First Year | 30 |
| Senior | 60 |
| Teaching Fellow | 85 |
| Tenured Professor | 125 |
| One in a Crillion (the rarest answers of all) | 200 |
| Not on the list of accepted answers, or no answer before the timer runs out | 0 |

At first, each answer's rarity comes from tiers we set by hand. Once twenty or more players have given accepted answers to a prompt, rarity is calculated from what people have actually said: an answer given by under 1% of players is Tenured Professor, and an answer nobody has given before is One in a Crillion.

After each answer, a glowing light sinks down a gauge of the six tiers, from Tourist at the top to One in a Crillion at the bottom. It pings at each tier it passes while your points tally climbs, and it hesitates before each deeper level, so you can't tell where it will stop until it moves. The better your answer, the deeper it goes. A wrong answer makes the light flicker red and go out. You can tap the card or press Enter to skip straight to the result, then click **Dive deeper** to move on.

Each prompt also sinks you one ocean zone deeper, from the Surface through the Sunlight, Twilight and Midnight Zones, the Abyss and the Trench, down to the Bottom at 36,000 feet. The water darkens as you go. A bar at the top shows your depth, your score and a marker for each prompt, and the highest score you can reach is 1,200. When you finish, a dive log lists each prompt with its ocean zone, the answer you gave, the tier it earned and the most common answers from other players. The **Copy your dive log** button copies your score and a row of symbols showing your tiers without giving away any of your answers.

### Fake News Crimson: spot the real headline

In Fake News Crimson you play five rounds, and in each one you see two headlines. One of them really ran in The Harvard Crimson, and the other was made up by us for this game. Your job is to pick the real one. Unlike the other three games, you can play this one as many times as you like.

> **If you're running the code yourself:** the app needs about a minute after `flask run` to download its first real headlines from thecrimson.com. If you open Fake News Crimson during that minute, you'll see "Still collecting headlines from The Crimson. Try again in a minute!" Nothing is broken: wait a minute, then click **Start Reading** again. This needs an internet connection.

Click **Start Reading** to begin. Two headlines appear, labeled A and B, and each one shows which section of the paper it's from: News, Opinion, Arts, Sports or Magazine. The fake headline is usually from the same section as the real one, so the label alone won't give the answer away. Click the headline you think is real, or press A or B (or 1 or 2) on your keyboard.

Once you choose, both headlines are marked as real or fake. You'll also see the real article's photo, a short summary of the story and a **Read it on The Crimson** link if you want to read the full article. Click **Next round**, or press Enter, to continue.

After all five rounds, you receive a rank based on how many real headlines you spotted. Getting all five right makes you Editor-in-Chief. Four correct makes you Managing Editor, three makes you a Staff Writer, two makes you a Comper and one makes you a Tourist. You'll also get a list of the day's real stories.

To play again, click **Print Another Edition**. The game avoids headlines you saw in your last three games, so you won't keep seeing the same ones. If you're logged in, only your first game of each day counts toward the Leaderboard.

### Daily rules for every game

Yardle, Crimnections and Crillion each have one puzzle per day, the same for everyone, and all three reset at midnight Eastern time. Fake News Crimson can be played as many times as you like. You don't need an account to play any of the games, but if you register and log in, your results are saved and you appear on the Leaderboard.

### Creating an account and logging in

You don't need an account to play any of the games, but creating one lets you save your results and appear on the Leaderboard. To make one, click **Log In** in the top bar, then click the **Create an account** link on the login page. The registration form asks for three things:

- **Username:** 3 to 20 characters long, using only letters, numbers and underscores, for example `test_user1`.
- **Email:** any address written in the usual format, like `name@example.com`. We never send any emails.
- **Password:** at least 8 characters, typed twice to make sure there are no typos.

When you click the button to register, your account is created and you are logged in right away, with a "Welcome to Crimson Games" message showing your username. If something is wrong with the form, a red message explains the problem, such as the username already being taken, the two passwords not matching, or the password being too short. Passwords are never stored as plain text; the site only keeps a secure, scrambled version (a hash) of each one.

While you're logged in, the top bar greets you with "Hi" and your username, and shows a **Log Out** button you can click when you're done. To log back in later, click **Log In** and enter either your username or your email, along with your password. Once you're logged in, every game you finish is saved to your account.

### Leaderboard

The Leaderboard shows how logged-in players compare with each other. Click **Leaderboard** in the top bar to open it. There is one table for each of the four games, and each table lists the top 10 players, with their points added up across every day they have played.

Each game awards points differently:

| Game | Points per day |
|---|---|
| Yardle | 6 for a win in one guess, 5 for a win in two, and so on down to 1 for a win on the sixth guess; 0 for a loss |
| Crimnections | 1 for each group you find, plus 1 bonus point for each unused mistake if you solve the whole board (up to 8) |
| Fake News Crimson | 1 for each real headline you spot (up to 5); only your first game of the day counts, so extra editions won't raise your score |
| Crillion | Your Crillion total for the day (up to 1,200) |

Only finished games count, so a puzzle you leave halfway doesn't add anything. Players with the same total share the same rank, and when you're logged in, your own row is highlighted so you can find yourself quickly. The Leaderboard also updates by itself while you have it open, so you can watch scores change without reloading the page.

---

## Testing tips and FAQ

**I finished today's puzzle. How do I play again to test it?**
Yardle, Crimnections and Crillion allow one game per day. To play again as a guest, open the site in a private/incognito window, or clear the site's cookies. For Crillion, a logged-in player's progress is tied to the account, so register a new account to get a fresh game. Fake News Crimson can be replayed anytime with **Print Another Edition**.

**How do I see results on the Leaderboard?**
Register, log in, then finish a game; unfinished games don't count. Then open the Leaderboard. To see several players ranked, register two or three accounts in different private windows.

**Crillion says there are no prompts.**
Setup step 3 was skipped, or the command was run without `--db instance/crimson.db`. In the project folder, run `python3 seed_crillion.py --db instance/crimson.db` and reload the page.

**Fake News Crimson says "Still collecting headlines from The Crimson."**
The app is still downloading its first headlines. Wait about a minute and try again. This needs an internet connection.

**`flask: command not found`.**
The packages aren't installed yet; go back to Setup step 2. You can also start the app with `python3 -m flask run --port 5020 --debug`.

**"Address already in use" / port 5020 is busy.**
Another copy of the app is still running. Stop it by pressing `Ctrl+C` in its terminal, or start this one on a different port with `flask run --port 5021 --debug` and open the new link that appears.

**The Share or Copy button didn't copy anything.**
Browsers only allow copying from `localhost`, `127.0.0.1` or `https://` addresses. On any other address, the game shows the text in a box so you can copy it yourself.

**When do puzzles change?**
At midnight Eastern time (America/New_York), whatever your own time zone. If Yardle or Crimnections is open across midnight, it tells you a new puzzle is out and reloads. For Crillion, reload the page to get the new day's prompts.

**How do I start over with a clean database?**
Stop the server, delete the file `instance/crimson.db`, then repeat Setup step 3. This erases all local accounts, scores and downloaded headlines.
