"""Run sample traveller profiles and print the top results (use this in your report)."""
import recommender
from config import STARTS

# (label, interests, month, budget per day in rupees, preferred temperature, start, radius in km)
PROFILES = [
    ("Beach day trip from Mumbai", ["beach"], 12, 3000, 30, "Mumbai", 100),
    ("Waterfalls and hills from Pune", ["nature", "hills"], 8, 3000, 24, "Pune", 100),
    ("Forts and temples from Nashik", ["heritage", "spiritual"], 11, 2000, 28, "Nashik", 150),
    ("Trekking weekend from Thane", ["adventure", "hills"], 10, 2200, 28, "Thane", 120),
]

for label, interests, month, budget, temp, start, km in PROFILES:
    lat, lon = STARTS[start]
    out = recommender.recommend(interests, month, budget, temp, lat, lon, km)
    print(f"\n=== {label} ({out['total']} spots within {km} km of {start}) ===")
    for r in out["places"][:5]:
        print(f"{r['name'][:32]:32s} {r['score']:3d}/100  {r['reason']}")
