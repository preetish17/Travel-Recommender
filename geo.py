import math

ROAD_FACTOR = 1.3   # road distance is roughly 1.3 x the straight-line distance
AVG_SPEED = 50      # average road speed in km/h


def haversine(lat1, lon1, lat2, lon2):
    """Straight-line distance in km between two coordinates."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


def road_km(lat1, lon1, lat2, lon2):
    return round(ROAD_FACTOR * haversine(lat1, lon1, lat2, lon2))
