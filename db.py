import json
import sqlite3

DB_PATH = "travel.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS spots (
            id TEXT PRIMARY KEY, name TEXT, category TEXT, lat REAL, lon REAL, notability INTEGER,
            wikidata TEXT DEFAULT '', wikipedia TEXT DEFAULT '', description TEXT DEFAULT '', text TEXT DEFAULT '',
            cat_themes TEXT DEFAULT '{}', themes TEXT DEFAULT '{}');
        CREATE TABLE IF NOT EXISTS climate (
            station TEXT, month INTEGER, avg_max REAL, avg_min REAL, rain_mm REAL, rain_days REAL,
            PRIMARY KEY (station, month));
        """)


# ---------- spots ----------
def save_spots(spots):
    with connect() as c:
        c.execute("DELETE FROM spots")
        for s in spots:
            c.execute("""INSERT INTO spots (id,name,category,lat,lon,notability,wikidata,wikipedia,cat_themes)
                         VALUES (?,?,?,?,?,?,?,?,?)""",
                      (s["id"], s["name"], s["category"], s["lat"], s["lon"], s["notability"],
                       s.get("wikidata", ""), s.get("wikipedia", ""), json.dumps(s["cat_themes"])))


def spots_for_wikipedia_lookup():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT id, wikidata FROM spots WHERE wikipedia='' AND wikidata!=''")]


def set_wikipedia(spot_id, title):
    with connect() as c:
        c.execute("UPDATE spots SET wikipedia=? WHERE id=?", (title, spot_id))


def spots_needing_text():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT id, name, wikipedia FROM spots WHERE wikipedia!='' AND text=''")]


def set_text(spot_id, text, description):
    with connect() as c:
        c.execute("UPDATE spots SET text=?, description=? WHERE id=?", (text, description, spot_id))


def get_spot_rows():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT id, text, cat_themes FROM spots")]


def set_themes(spot_id, themes):
    with connect() as c:
        c.execute("UPDATE spots SET themes=? WHERE id=?", (json.dumps(themes), spot_id))


def load_spots():
    with connect() as c:
        out = []
        for r in c.execute("SELECT id,name,category,lat,lon,notability,wikipedia,description,cat_themes,themes FROM spots"):
            d = dict(r)
            d["themes"] = json.loads(d["themes"] or "{}") or json.loads(d["cat_themes"] or "{}")
            d.pop("cat_themes", None)
            out.append(d)
        return out


# ---------- climate ----------
def climate_exists(station):
    with connect() as c:
        return c.execute("SELECT 1 FROM climate WHERE station=?", (station,)).fetchone() is not None


def save_climate(station, rows):
    with connect() as c:
        for r in rows:
            c.execute("INSERT OR REPLACE INTO climate VALUES (?,?,?,?,?,?)",
                      (station, r["month"], r["avg_max"], r["avg_min"], r["rain_mm"], r["rain_days"]))


def load_climate():
    with connect() as c:
        out = {}
        for r in c.execute("SELECT * FROM climate ORDER BY station, month"):
            out.setdefault(r["station"], {})[r["month"]] = dict(r)
        return out
