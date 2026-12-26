"""Step 2: five years of weather history for each weather station, using the Open-Meteo API."""
import pandas as pd

import db
from config import HUBS
from net import get_json

YEARS = (2021, 2025)


def get_climate(lat, lon):
    data = get_json("https://archive-api.open-meteo.com/v1/archive", {
        "latitude": lat, "longitude": lon,
        "start_date": f"{YEARS[0]}-01-01", "end_date": f"{YEARS[1]}-12-31",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum", "timezone": "auto"})
    df = pd.DataFrame(data["daily"])
    t = pd.to_datetime(df["time"])
    df["year"], df["month"] = t.dt.year, t.dt.month
    df["wet"] = (df["precipitation_sum"].fillna(0) >= 2.5).astype(int)
    per_month = (df.groupby(["year", "month"]).agg(rain=("precipitation_sum", "sum"), wet=("wet", "sum"))
                   .reset_index().groupby("month").agg(rain_mm=("rain", "mean"), rain_days=("wet", "mean")))
    temps = df.groupby("month").agg(avg_max=("temperature_2m_max", "mean"), avg_min=("temperature_2m_min", "mean"))
    out = temps.join(per_month).reset_index()
    return [{"month": int(r.month), "avg_max": round(r.avg_max, 1), "avg_min": round(r.avg_min, 1),
             "rain_mm": round(r.rain_mm, 1), "rain_days": round(r.rain_days, 1)} for r in out.itertuples()]


def main():
    db.init_db()
    for name, lat, lon, _ in HUBS:
        if db.climate_exists(name):
            print(f"[skip] {name}")
            continue
        try:
            db.save_climate(name, get_climate(lat, lon))
            print(f"[ok]   {name}")
        except Exception as e:
            print(f"[fail] {name}: {e}")


if __name__ == "__main__":
    main()
