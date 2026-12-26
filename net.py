import time

import requests

HEADERS = {"User-Agent": "WayfinderMiniProject/3.0 (student project)"}


def get_json(url, params, tries=3):
    """GET a JSON API with a time-out and a few polite retries."""
    r = None
    for i in range(tries):
        r = requests.get(url, params=params, headers=HEADERS, timeout=40)
        if r.status_code == 200:
            return r.json()
        time.sleep(2 * (i + 1))
    r.raise_for_status()
