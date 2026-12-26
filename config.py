import os

# Area in which tourist spots are collected: (south, west, north, east) in degrees.
# It covers Mumbai, Pune, Nashik, the Konkan coast, the Western Ghats and parts of Gujarat and Marathwada.
BBOX = (16.8, 72.3, 20.9, 75.3)

# Public Overpass API server (OpenStreetMap data). Change it here or with the OVERPASS_URL environment variable.
OVERPASS_URL = os.environ.get("OVERPASS_URL", "https://overpass-api.de/api/interpreter")

# Weather stations and cost zones: (name, latitude, longitude, estimated budget in rupees per person per day).
# Every tourist spot takes its climate and its daily cost from the nearest station.
# The budgets are rough mid-range estimates (stay + food + local travel). Edit them freely.
HUBS = [
    ("Mumbai", 19.0760, 72.8777, 4500), ("Lonavala", 18.7557, 73.4091, 3000), ("Alibag", 18.6414, 72.8722, 3200),
    ("Murud", 18.3270, 72.9640, 2500), ("Matheran", 18.9866, 73.2676, 3000), ("Karjat", 18.9100, 73.3200, 2500),
    ("Igatpuri", 19.6950, 73.5600, 2500), ("Nashik", 19.9975, 73.7898, 2500), ("Trimbak", 19.9320, 73.5300, 1800),
    ("Shirdi", 19.7667, 74.4770, 1800), ("Mahabaleshwar", 17.9237, 73.6586, 3500), ("Panchgani", 17.9240, 73.8000, 3000),
    ("Pune", 18.5204, 73.8567, 3200), ("Bhandardara", 19.5400, 73.7600, 2200), ("Malshej Ghat", 19.3500, 73.7800, 2200),
    ("Kashid", 18.4400, 72.9100, 2800), ("Dapoli", 17.7600, 73.1800, 2500), ("Ganpatipule", 17.1450, 73.2700, 2200),
    ("Kolhapur", 16.7050, 74.2433, 2200), ("Panhala", 16.8100, 74.1100, 1800), ("Satara", 17.6800, 74.0200, 2000),
    ("Aurangabad", 19.8762, 75.3433, 2500), ("Bhimashankar", 19.0720, 73.5360, 1800), ("Pandharpur", 17.6800, 75.3200, 1500),
    ("Jawhar", 19.9100, 73.2300, 1800), ("Kolad", 18.4100, 73.3100, 2800), ("Vasai", 19.3919, 72.8397, 1800),
    ("Harihareshwar", 17.9800, 73.0200, 2000), ("Ratnagiri", 16.9902, 73.3120, 2200), ("Daman", 20.3974, 72.8328, 2800),
    ("Silvassa", 20.2766, 73.0169, 2200), ("Saputara", 20.5700, 73.7500, 2200), ("Surat", 21.1702, 72.8311, 2500),
    ("Ahmednagar", 19.0948, 74.7480, 1800), ("Sangli", 16.8524, 74.5815, 1800), ("Dahanu", 19.9700, 72.7300, 2200),
]

# Starting points offered in the drop-down: (latitude, longitude). The user can also click anywhere on the map.
STARTS = {
    "Mumbai": (19.0760, 72.8777),
    "Navi Mumbai": (19.0330, 73.0297),
    "Thane": (19.2183, 72.9781),
    "Pune": (18.5204, 73.8567),
    "Nashik": (19.9975, 73.7898),
}

# category -> (label shown to the user, colour group on the map)
CATEGORIES = {
    "beach": ("Beach", "beach"), "waterfall": ("Waterfall", "nature"), "hot_spring": ("Hot spring", "nature"),
    "fort": ("Fort", "heritage"), "castle": ("Fort", "heritage"), "ruins": ("Heritage site", "heritage"),
    "caves": ("Cave", "heritage"), "peak": ("Peak", "hills"), "viewpoint": ("Viewpoint", "hills"),
    "attraction": ("Attraction", "family"), "museum": ("Museum", "heritage"), "zoo": ("Zoo or theme park", "family"),
    "nature_reserve": ("Nature reserve", "nature"), "park": ("Park or garden", "nature"),
    "temple": ("Place of worship", "spiritual"), "lake": ("Lake", "nature"),
}
THEME_NAMES = ["beach", "hills", "heritage", "spiritual", "nature", "adventure", "family"]
