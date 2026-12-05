import argparse
import logging
import os
import re
import sqlite3
import threading
import time
from contextlib import closing
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import requests

log = logging.getLogger("crimson_scraper")

SITE = "https://www.thecrimson.com"
LISTENING_PAGES = ["/", "/section/news/", "/section/opinion/", "/section/sports/",
                   "/section/arts/", "/section/fm", "/section/metro"]
USER_AGENT = "CrimsonGamesBot/1.0 (student fan project; headline quiz linking back to articles)"
TIMEOUT = 15
PAUSE = 1.0
POLL_MINUTES = float(os.environ.get("FAKENEWS_POLL_MINUTES", "10"))
BACKFILL_TARGET = 150
MIN_ARTICLES = 40

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATABASE = os.path.join(BASE_DIR, "crimson.db")

ARTICLE_PATH = re.compile(r"^/article/(\d{4})/(\d{1,2})/(\d{1,2})/([^/?#]+)/?$")
TITLE_SUFFIX = re.compile(r"\s*\|\s*The Harvard Crimson\s*$", re.I)
SECTION_JSON = re.compile(r'"articleSection"\s*:\s*"([^"]{1,40})"')

SECTION_NAMES = {"fm": "Magazine", "fifteen minutes": "Magazine", "magazine": "Magazine", "news": "News",
                 "opinion": "Opinion", "arts": "Arts", "sports": "Sports", "metro": "Metro",
                 "blog": "Blog", "flyby": "Blog", "multimedia": "Multimedia"}

class _PageParser(HTMLParser):
    """Collects <meta property/name=... content=...> and every <a href>."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.links = {}, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            key = a.get("property") or a.get("name")
            if key and a.get("content") and key not in self.meta:
                self.meta[key] = a["content"]
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])

def _parse(html):
    parser = _PageParser()
    parser.feed(html)
    return parser

def canonical_article_url(href):
    """'https://www.thecrimson.com/article/2026/12/1/slug/' for any link to an article, else None"""

    if not href:
        return None
    parts = urlsplit(urljoin(SITE + "/", href.strip()))
    if parts.netloc not in ("www.thecrimson.com", "thecrimson.com"):
        return None
    m = ARTICLE_PATH.match(parts.path)
    if not m:
        return None
    y, mo, d, slug = m.groups()
    return f"{SITE}/article/{y}/{int(mo)}/{int(d)}/{slug}/"

def published_date(url):
    m = ARTICLE_PATH.match(urlsplit(url).path)
    if not m:
        return None
    y, mo, d, _ = m.groups()
    return f"{y}-{int(mo):02d}-{int(d):02d}"

def article_links(html):
    seen = []
    for href in _parse(html).links:
        url = canonical_article_url(href)
        if url and url not in seen:
            seen.append(url)
    return seen

def clean_title(text):
    text = unescape(text or "")
    text = TITLE_SUFFIX.sub("", text)
    return re.sub(r"\s+", " ", text).strip()

def parse_section(html):
    m = SECTION_JSON.search(html)
    if not m:
        return None
    name = unescape(m.group(1)).strip()
    return SECTION_NAMES.get(name.lower(), name.title()) if name else None

def parse_article(html, url):
    meta = _parse(html).meta
    title = clean_title(meta.get("twitter:title") or meta.get("og:title"))
    if not title:
        return None
    image = meta.get("og:image") or meta.get("twitter:image")
    if image and not image.startswith("https://"):
        image = None
    return {
        "url": url,
        "title": title,
        "section": parse_section(html),
        "image_url": image,
        "description": clean_title(meta.get("og:description")) or None,
        "published": published_date(url),
    }


def migrate(database=DEFAULT_DATABASE):
    with closing(sqlite3.connect(database)) as db, db:
        with open(os.path.join(BASE_DIR, "schema_fakenews.sql"), encoding="utf-8") as f:
            db.executescript(f.read())
        for table in ("fakenews_articles", "fakenews_fakes"):
            if "section" not in {r[1] for r in db.execute(f"PRAGMA table_info({table})")}:
                db.execute(f"ALTER TABLE {table} ADD COLUMN section TEXT")

def _get(session, url):
    resp = session.get(url, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.text

def _new_session():
    s = requests.Session()
    s.headers["User-Agent"] = USER_AGENT
    return s

def known_urls(db):
    return {r[0] for r in db.execute("SELECT url FROM fakenews_articles")}

def save_article(db, article):
    with db:
        cur = db.execute(
            "INSERT OR IGNORE INTO fakenews_articles (url, title, section, image_url, description, published)"
            "VALUES (:url, :title, :section, :image_url, :description, :published)", article)
    return cur.rowcount == 1

def listening_urls(session):
    found = []
    for path in LISTENING_PAGES:
        try:
            for url in article_links(_get(session, SITE + path)):
                if url not in found:
                    found.append(url)
        except requests.RequestException as e:
            log.warning("Could not read %s: %s", path, e)
    return found

def update(database=DEFAULT_DATABASE, backfill=False, target=BACKFILL_TARGET, session=None):
    session = session or _new_session()
    with closing(sqlite3.connect(database)) as db:
        known = known_urls(db)
        queue = [u for u in listening_urls(session) if u not in known]
        queued, added = set(queue), 0
        while queue:
            if backfill and len(known) >= target:
                break
            url = queue.pop(0)
            try:
                html = _get(session, url)
            except requests.RequestException as e:
                log.warning("Could not read %s: %s", url, e)
                continue
            article = parse_article(html, url)
            if article and save_article(db, article):
                added += 1
                log.info("Added: %s", article["title"])
            known.add(url)
            if backfill:
                for link in article_links(html):
                    if link not in known and link not in queued:
                        queue.append(link)
                        queued.add(link)
            time.sleep(PAUSE)
    return added

def fill_sections(database=DEFAULT_DATABASE, limit=25, session=None):
    session = session or _new_session()
    with closing(sqlite3.connect(database)) as db:
        rows = db.execute("SELECT id, url FROM fakenews_articles WHERE section is NULL "
                          "ORDER BY published DESC LIMIT ?", (limit,)).fetchall()
        filled = 0
        for article_id, url in rows:
            try:
                section = parse_section(_get(session, url)) or "News"
            except requests.RequestException as e:
                log.warning("Could not read %s: %s", url, e)
                continue
            with db:
                db.execute("UPDATE fakenews_articles SET section = ? WHERE id = ?", (section, article_id))
            filled += 1
            time.sleep(PAUSE)
    return filled

_watcher_lock = threading.Lock()
_watcher_started = False

def watch(database=DEFAULT_DATABASE, minute=POLL_MINUTES, stop=None):
    session = _new_session()
    last_seen = None
    while stop is None or not stop.is_set():
        try:
            with closing(sqlite3.connect(database)) as db:
                count = db.execute("SELECT COUNT(*) FROM fakenews_articles").fetchone()[0]
            if count < MIN_ARTICLES:
                log.info("Only %d articles saved: backfilling", count)
                update(database, backfill=True, session=session)
            else:
                current = set(listening_urls(session))
                if current and current != last_seen:
                    added = update(database, session=session)
                    if added:
                        log.info("The Crimson was updated: %d new headline(s)", added)
                    last_seen = current
            fill_sections(database, session=session)
        except Exception:
            log.exception("Crimson update failed: will retry")
        if stop is not None:
            stop.wait(minute * 60)
        else:
            time.sleep(minute * 60)

def start_watcher(database=DEFAULT_DATABASE, minutes=POLL_MINUTES):
    global _watcher_started
    if minutes <= 0:
        return False
    with _watcher_lock:
        if _watcher_started:
            return False
        _watcher_started = True
    threading.Thread(target=watch, args=(database, minutes), name="crimson-watcher", daemon=True).start()
    return True

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    ap = argparse.ArgumentParser(description="Collection headlines from thecrimson.com")
    ap.add_argument("--backfill", action="store_true", help="follow links between articles (first fill)")
    ap.add_argument("--target", type=int, default=BACKFILL_TARGET, help="stop backfilling at this many articles")
    ap.add_argument("--watch", action="store_true", help="keep checking every FAKENEWS_POLL_MINUTES")
    ap.add_argument("--sections", action="store_true", help="look up sections for saved articles missing one")
    ap.add_argument("--db", default=DEFAULT_DATABASE)
    args = ap.parse_args()

    migrate(args.db)
    if args.sections:
        print(f"Filled in {fill_sections(args.db, limit=10_000)} section(s).")
    elif args.watch:
        watch(args.db)
    else:
        n = update(args.db, backfill=args.backfill, target=args.target)
        with closing(sqlite3.connect(args.db)) as conn:
            total = conn.execute("SELECT COUNT(*) FROM fakenews_articles").fetchone()[0]
        print(f"Added {n} new headline(s); {total} in the database.")
