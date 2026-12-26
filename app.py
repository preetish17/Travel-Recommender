import json
import os
import threading
import webbrowser

import requests
from flask import Flask, jsonify, render_template, request

import db
import recommender
from config import BBOX, STARTS
from net import HEADERS

app = Flask(__name__)

IMG_FILE = "data/images.json"
_road_cache = {}


def num(name, default, low, high):
    try:
        return max(low, min(float(request.args.get(name, default)), high))
    except ValueError:
        return default


def load_img_cache():
    if os.path.exists(IMG_FILE):
        with open(IMG_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/config")
def config():
    return jsonify({"starts": {k: list(v) for k, v in STARTS.items()}, "bbox": BBOX, **recommender.counts()})


@app.route("/api/recommend")
def recommend():
    interests = [i for i in request.args.get("interests", "").split(",") if i]
    return jsonify(recommender.recommend(
        interests, int(num("month", 1, 1, 12)), num("budget", 2500, 500, 20000), num("temp", 30, 10, 45),
        num("lat", 19.076, 10, 30), num("lon", 72.8777, 60, 90), num("maxkm", 100, 5, 300),
        request.args.get("norain") == "1", int(num("minscore", 0, 0, 100)), int(num("days", 2, 1, 14)),
        request.args.get("sort", "match")))


@app.route("/api/spot/<spot_id>")
def spot(spot_id):
    lat, lon = request.args.get("lat"), request.args.get("lon")
    s = recommender.get_spot(spot_id, float(lat) if lat else None, float(lon) if lon else None)
    return jsonify(s) if s else (jsonify({"error": "Spot not found"}), 404)


@app.route("/api/forecast/<spot_id>")
def forecast(spot_id):
    s = recommender.get_spot(spot_id)
    if not s:
        return jsonify({"error": "Spot not found"}), 404
    try:
        r = requests.get("https://api.open-meteo.com/v1/forecast", headers=HEADERS, timeout=10, params={
            "latitude": s["lat"], "longitude": s["lon"], "timezone": "auto", "forecast_days": 7,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum"})
        d = r.json()["daily"]
        return jsonify([{"date": d["time"][i], "max": d["temperature_2m_max"][i], "min": d["temperature_2m_min"][i],
                         "rain": d["precipitation_sum"][i]} for i in range(len(d["time"]))])
    except Exception:
        return jsonify({"error": "Forecast unavailable right now"}), 502


@app.route("/api/image/<spot_id>")
def image(spot_id):
    s = recommender.get_spot(spot_id)
    if not s or not s["wikipedia"]:          # only spots with a Wikipedia page get a photo, so it is never the wrong one
        return jsonify({"url": None})
    cache = load_img_cache()
    if spot_id in cache:
        return jsonify({"url": cache[spot_id]})
    try:
        r = requests.get("https://en.wikipedia.org/w/api.php", headers=HEADERS, timeout=10, params={
            "action": "query", "titles": s["wikipedia"], "prop": "pageimages", "format": "json",
            "pithumbsize": 900, "redirects": 1})
        page = next(iter(r.json()["query"]["pages"].values()))
        url = page.get("thumbnail", {}).get("source")
    except Exception:
        url = None
    if url:
        cache[spot_id] = url
        os.makedirs(os.path.dirname(IMG_FILE), exist_ok=True)
        with open(IMG_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f)
    return jsonify({"url": url})


@app.route("/api/road/<spot_id>")
def road(spot_id):
    """Real driving distance and time from the OSRM routing API (light use, results cached)."""
    s = recommender.get_spot(spot_id)
    if not s:
        return jsonify({"error": "Spot not found"}), 404
    slat, slon = num("slat", 19.076, 10, 30), num("slon", 72.8777, 60, 90)
    key = (round(slat, 3), round(slon, 3), spot_id)
    if key in _road_cache:
        return jsonify(_road_cache[key])
    try:
        r = requests.get(f"https://router.project-osrm.org/route/v1/driving/{slon},{slat};{s['lon']},{s['lat']}",
                         params={"overview": "false"}, headers=HEADERS, timeout=10)
        route = r.json()["routes"][0]
        out = {"km": round(route["distance"] / 1000), "minutes": round(route["duration"] / 60)}
        _road_cache[key] = out
        return jsonify(out)
    except Exception:
        return jsonify({"error": "Road distance unavailable right now"}), 502


if __name__ == "__main__":
    db.init_db()
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(debug=True)
