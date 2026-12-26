"""Step 1: find real tourist spots from OpenStreetMap using the Overpass API."""
import json
import os
import re
import time

import requests

import db
from config import BBOX, CATEGORIES, OVERPASS_URL
from geo import haversine
from net import HEADERS

RAW_DIR = "data/raw"
MAX_SPOTS = 800   # keep the most notable spots only

# category -> Overpass selectors. Spots such as temples and parks must have a Wikidata link,
# which filters out the thousands of tiny local places and keeps the notable ones.
QUERIES = {
    "beach": ['["natural"="beach"]["name"]'],
    "waterfall": ['["waterway"="waterfall"]["name"]'],
    "hot_spring": ['["natural"="hot_spring"]["name"]'],
    "fort": ['["historic"="fort"]["name"]'],
    "castle": ['["historic"="castle"]["name"]'],
    "ruins": ['["historic"~"ruins|archaeological_site|monument|memorial|palace"]["name"]["wikidata"]'],
    "caves": ['["natural"="cave_entrance"]["name"]'],
    "peak": ['["natural"="peak"]["name"]["wikidata"]'],
    "viewpoint": ['["tourism"="viewpoint"]["name"]'],
    "attraction": ['["tourism"="attraction"]["name"]'],
    "museum": ['["tourism"="museum"]["name"]'],
    "zoo": ['["tourism"~"zoo|theme_park|aquarium"]["name"]'],
    "nature_reserve": ['["leisure"="nature_reserve"]["name"]', '["boundary"~"national_park|protected_area"]["name"]'],
    "park": ['["leisure"~"park|garden"]["name"]["wikidata"]'],
    "temple": ['["amenity"="place_of_worship"]["name"]["wikidata"]'],
    "lake": ['["natural"="water"]["water"~"lake|reservoir"]["name"]["wikidata"]'],
}

# how strongly each category expresses each theme (0 to 1)
THEME_MAP = {
    "beach": {"beach": 1.0, "nature": 0.3}, "waterfall": {"nature": 1.0, "adventure": 0.5, "hills": 0.3},
    "hot_spring": {"nature": 0.8, "family": 0.3}, "fort": {"heritage": 1.0, "hills": 0.4, "adventure": 0.4},
    "castle": {"heritage": 1.0, "hills": 0.4, "adventure": 0.4}, "ruins": {"heritage": 1.0},
    "caves": {"heritage": 0.6, "adventure": 0.6, "nature": 0.4}, "peak": {"hills": 1.0, "adventure": 0.8, "nature": 0.5},
    "viewpoint": {"hills": 0.9, "nature": 0.6}, "attraction": {"family": 0.4, "heritage": 0.3},
    "museum": {"heritage": 0.8, "family": 0.4}, "zoo": {"family": 1.0, "nature": 0.4},
    "nature_reserve": {"nature": 1.0, "adventure": 0.4, "hills": 0.3}, "park": {"nature": 0.7, "family": 0.5},
    "temple": {"spiritual": 1.0, "heritage": 0.3}, "lake": {"nature": 0.9, "family": 0.3, "hills": 0.2},
}
LATIN = re.compile(r"[A-Za-z]")


def run_query(label, selectors):
    os.makedirs(RAW_DIR, exist_ok=True)
    path = os.path.join(RAW_DIR, f"overpass_{label}.json")
    if os.path.exists(path):                      # cached: never ask the server twice
        return json.load(open(path, encoding="utf-8"))
    s, w, n, e = BBOX
    body = "".join(f"nwr{sel}({s},{w},{n},{e});" for sel in selectors)
    ql = f"[out:json][timeout:120];({body});out center tags;"
    r = None
    for i in range(3):
        r = requests.post(OVERPASS_URL, data={"data": ql}, headers=HEADERS, timeout=180)
        if r.status_code == 200:
            elements = r.json().get("elements", [])
            json.dump(elements, open(path, "w", encoding="utf-8"))
            time.sleep(3)                          # be polite to the volunteer server
            return elements
        time.sleep(10 * (i + 1))
    raise RuntimeError(f"Overpass returned status {r.status_code}")


def parse(label, elements):
    spots = []
    for el in elements:
        tags = el.get("tags", {})
        name = (tags.get("name:en") or tags.get("name") or "").strip()
        if not LATIN.search(name):
            continue
        lat = el.get("lat", el.get("center", {}).get("lat"))
        lon = el.get("lon", el.get("center", {}).get("lon"))
        if lat is None or lon is None:
            continue
        wp = tags.get("wikipedia", "")
        notability = 1
        notability += 2 if tags.get("wikidata") else 0
        notability += 2 if wp else 0
        notability += 1 if (tags.get("website") or tags.get("contact:website")) else 0
        notability += 1 if (tags.get("wikimedia_commons") or tags.get("image")) else 0
        spots.append({"id": f"{el['type'][0]}{el['id']}", "name": name, "category": label, "lat": lat, "lon": lon,
                      "notability": notability, "wikidata": tags.get("wikidata", ""),
                      "wikipedia": wp[3:] if wp.startswith("en:") else "", "cat_themes": THEME_MAP[label]})
    return spots


def dedupe(spots):
    """Keep the most notable spot when several share a name within 3 km."""
    kept, seen = [], {}
    for s in sorted(spots, key=lambda x: -x["notability"]):
        key = s["name"].lower()
        if any(haversine(s["lat"], s["lon"], la, lo) < 3 for la, lo in seen.get(key, [])):
            continue
        seen.setdefault(key, []).append((s["lat"], s["lon"]))
        kept.append(s)
    return kept


def main():
    db.init_db()
    all_spots = []
    for label, selectors in QUERIES.items():
        try:
            found = parse(label, run_query(label, selectors))
            print(f"[ok]   {label:15s} {len(found):4d} found")
            all_spots += found
        except Exception as e:
            print(f"[fail] {label}: {e}  (run again later; finished queries are cached)")
    spots = dedupe(all_spots)[:MAX_SPOTS]
    db.save_spots(spots)
    print(f"Saved {len(spots)} tourist spots (from {len(all_spots)} found).")


if __name__ == "__main__":
    main()
