import math
import os

import db
from config import CATEGORIES, HUBS, THEME_NAMES
from geo import AVG_SPEED, haversine, road_km

W_INTEREST, W_CLIMATE, W_BUDGET, W_DISTANCE, W_POPULARITY = 0.35, 0.25, 0.15, 0.10, 0.15
HEAVY_RAIN_MM = 300     # a month with this much rain counts as heavy rain
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_CACHE = {"stamp": "unset", "spots": [], "climate": {}, "by_id": {}}


def _data():
    """Load the database into memory once, and again only if the database file changes."""
    stamp = os.path.getmtime(db.DB_PATH) if os.path.exists(db.DB_PATH) else None
    if _CACHE["stamp"] != stamp:
        spots, climate = (db.load_spots(), db.load_climate()) if stamp else ([], {})
        hubs = [h for h in HUBS if h[0] in climate]
        usable = []
        for s in spots:
            if not hubs:
                break
            st = min(hubs, key=lambda h: haversine(s["lat"], s["lon"], h[1], h[2]))
            s["station"], s["station_km"] = st[0], round(haversine(s["lat"], s["lon"], st[1], st[2]))
            s["budget"] = st[3]
            s["label"], s["group"] = CATEGORIES.get(s["category"], (s["category"].title(), "family"))
            usable.append(s)
        _CACHE.update(stamp=stamp, spots=usable, climate=climate, by_id={s["id"]: s for s in usable})
    return _CACHE


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def interest_score(spot, interests):
    if not interests:
        return 0.5
    user = [1.0 if t in interests else 0.0 for t in THEME_NAMES]
    return cosine(user, [spot["themes"].get(t, 0.0) for t in THEME_NAMES])


def climate_score(row, pref_temp):
    temp_match = max(0.0, 1 - abs(row["avg_max"] - pref_temp) / 15)
    return 0.7 * temp_match + 0.3 * (1 - min(row["rain_mm"] / 500, 1))


def budget_score(cost, budget):
    return 1.0 if cost <= budget else max(0.0, 1 - (cost - budget) / budget)


def best_month(rows, pref_temp):
    return max((climate_score(r, pref_temp), m) for m, r in rows.items())[1]


def recommend(interests, month, budget, temp, lat, lon, max_km=100, avoid_rain=False,
              min_score=0, days=2, sort="match", limit=600):
    d = _data()
    results = []
    for s in d["spots"]:
        km = road_km(lat, lon, s["lat"], s["lon"])
        if km > max_km:
            continue
        rows = d["climate"][s["station"]]
        row = rows.get(month)
        if row is None:
            continue
        heavy = row["rain_mm"] >= HEAVY_RAIN_MM
        if avoid_rain and heavy:
            continue
        i, cl = interest_score(s, interests), climate_score(row, temp)
        b, dist = budget_score(s["budget"], budget), max(0.0, 1 - km / max(max_km, 1))
        pop = min(s["notability"] / 6, 1.0)
        total = W_INTEREST * i + W_CLIMATE * cl + W_BUDGET * b + W_DISTANCE * dist + W_POPULARITY * pop
        score = round(total * 100)
        if score < min_score:
            continue
        matched = [t for t in sorted(interests, key=lambda t: -s["themes"].get(t, 0)) if s["themes"].get(t, 0) >= 0.3 and t != s["group"]][:2]
        hours = round(km / AVG_SPEED, 1)
        parts = [s["label"]]
        if matched:
            parts.append("strong on " + " + ".join(matched))
        parts.append(f"about {round(row['avg_max'])}°C in {MONTHS[month - 1]}")
        if heavy:
            parts.append(f"heavy rain expected (~{round(row['rain_mm'])} mm)")
        parts.append("very close" if km < 5 else f"{km} km, about {hours} h by road")
        results.append({
            "id": s["id"], "name": s["name"], "label": s["label"], "group": s["group"], "lat": s["lat"], "lon": s["lon"],
            "score": score, "distance_km": km, "hours": hours,
            "breakdown": {"interest": round(i * 100), "climate": round(cl * 100), "budget": round(b * 100),
                          "distance": round(dist * 100), "popularity": round(pop * 100)},
            "budget_per_day": s["budget"], "trip_cost": s["budget"] * days, "heavy_rain": heavy,
            "rain_mm": round(row["rain_mm"]), "rain_days": round(row["rain_days"]), "avg_max": round(row["avg_max"]),
            "best_month": MONTHS[best_month(rows, temp) - 1], "station": s["station"],
            "top_themes": [t for t, v in sorted(s["themes"].items(), key=lambda kv: -kv[1])[:3] if v > 0],
            "reason": "; ".join(parts)})
    if sort == "nearest":
        results.sort(key=lambda r: (r["distance_km"], -r["score"]))
    else:
        results.sort(key=lambda r: -r["score"])
    return {"total": len(results), "places": results[:limit]}


def get_spot(spot_id, lat=None, lon=None):
    d = _data()
    s = d["by_id"].get(spot_id)
    if not s:
        return None
    out = {k: s[k] for k in ("id", "name", "label", "group", "lat", "lon", "wikipedia", "description",
                             "notability", "station", "station_km", "budget", "themes")}
    out["climate"] = [d["climate"][s["station"]][m] for m in sorted(d["climate"][s["station"]])]
    if lat is not None and lon is not None:
        out["distance_km"] = road_km(lat, lon, s["lat"], s["lon"])
    return out


def counts():
    return {"spots": len(_data()["spots"]), "stations": len(_data()["climate"])}
