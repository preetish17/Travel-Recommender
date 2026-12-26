"""Step 3: web scraping. Read the lead text of each spot's Wikipedia page with BeautifulSoup."""
import os
import re
import time
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

import db
from net import HEADERS, get_json

RAW_DIR = "data/raw"


def safe(text):
    return re.sub(r"[^A-Za-z0-9]+", "_", text)[:80]


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", text)).strip()


# ---------- API: Wikidata -> English Wikipedia page title (50 spots per request) ----------
def wikipedia_titles(qids):
    titles = {}
    for i in range(0, len(qids), 50):
        batch = qids[i:i + 50]
        data = get_json("https://www.wikidata.org/w/api.php", {
            "action": "wbgetentities", "ids": "|".join(batch), "props": "sitelinks",
            "sitefilter": "enwiki", "format": "json"})
        for qid, ent in data.get("entities", {}).items():
            link = ent.get("sitelinks", {}).get("enwiki")
            if link:
                titles[qid] = link["title"]
        time.sleep(1)
    return titles


# ---------- scraping: the Wikipedia page itself, cached on disk ----------
def scrape_page(title):
    os.makedirs(RAW_DIR, exist_ok=True)
    path = os.path.join(RAW_DIR, "wp_" + safe(title) + ".html")
    if os.path.exists(path):
        html = open(path, encoding="utf-8").read()
    else:
        resp = requests.get("https://en.wikipedia.org/wiki/" + quote(title.replace(" ", "_")), headers=HEADERS, timeout=20)
        if resp.status_code != 200:
            return "", ""
        html = resp.text
        open(path, "w", encoding="utf-8").write(html)
        time.sleep(1)                               # polite delay
    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one("div.mw-parser-output")
    if content is None:
        return "", ""
    paragraphs = [clean(p.get_text(" ", strip=True)) for p in content.find_all("p")]
    paragraphs = [p for p in paragraphs if len(p) > 40][:8]
    if not paragraphs:
        return "", ""
    description = paragraphs[0]
    if len(description) > 420:
        description = description[:420].rsplit(" ", 1)[0] + "..."
    return " ".join(paragraphs)[:6000], description


def main():
    db.init_db()
    lookup = db.spots_for_wikipedia_lookup()
    if lookup:
        try:
            found = wikipedia_titles(sorted({r["wikidata"] for r in lookup}))
            for r in lookup:
                if r["wikidata"] in found:
                    db.set_wikipedia(r["id"], found[r["wikidata"]])
            print(f"Found Wikipedia pages for {len(found)} Wikidata entries.")
        except Exception as e:
            print(f"[warn] Wikidata lookup failed: {e}")
    todo = db.spots_needing_text()
    print(f"Scraping {len(todo)} Wikipedia pages (about 1 second each)...")
    ok = 0
    for s in todo:
        try:
            text, description = scrape_page(s["wikipedia"])
            if text:
                db.set_text(s["id"], text, description)
                ok += 1
        except Exception as e:
            print(f"[fail] {s['name']}: {e}")
    print(f"Scraped text for {ok} of {len(todo)} spots.")


if __name__ == "__main__":
    main()
