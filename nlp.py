"""Step 4: text mining. TF-IDF theme scores from the scraped text, blended with the category themes."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

import db
from config import THEME_NAMES

KEYWORDS = {
    "beach": ["beach", "beaches", "coast", "coastal", "sea", "shore", "island", "sand", "surf"],
    "hills": ["hill", "hills", "mountain", "mountains", "peak", "valley", "plateau", "ghat", "ghats", "summit", "viewpoint", "cliff"],
    "heritage": ["fort", "forts", "history", "historic", "palace", "ancient", "ruins", "museum", "heritage", "architecture", "century", "dynasty", "maratha"],
    "spiritual": ["temple", "temples", "shrine", "pilgrimage", "pilgrims", "deity", "mosque", "church", "devotees", "worship", "religious", "jyotirlinga"],
    "nature": ["lake", "waterfall", "forest", "wildlife", "sanctuary", "park", "river", "dam", "birds", "garden", "reserve", "species"],
    "adventure": ["trek", "trekking", "hiking", "climbing", "rafting", "paragliding", "camping", "adventure", "cave", "caves"],
    "family": ["zoo", "amusement", "theme", "aquarium", "children", "family", "picnic", "boating", "garden", "museum"],
}
TEXT_WEIGHT = 0.3   # final theme = 70% category + 30% text, when the spot has scraped text


def build_theme_scores():
    rows = db.get_spot_rows()
    texted = [r for r in rows if len(r["text"]) > 200]
    text_scores = {}
    if texted:
        vec = TfidfVectorizer(stop_words="english", sublinear_tf=True)
        matrix = vec.fit_transform([r["text"] for r in texted])
        raw = np.zeros((len(texted), len(THEME_NAMES)))
        for j, theme in enumerate(THEME_NAMES):
            cols = [vec.vocabulary_[w] for w in KEYWORDS[theme] if w in vec.vocabulary_]
            if cols:
                raw[:, j] = matrix[:, cols].sum(axis=1).A1
        maxes = raw.max(axis=0)
        maxes[maxes == 0] = 1
        for i, r in enumerate(texted):
            text_scores[r["id"]] = raw[i] / maxes
    import json
    for r in rows:
        cat = json.loads(r["cat_themes"] or "{}")
        txt = text_scores.get(r["id"])
        themes = {}
        for j, t in enumerate(THEME_NAMES):
            c = cat.get(t, 0.0)
            themes[t] = round(float(c if txt is None else (1 - TEXT_WEIGHT) * c + TEXT_WEIGHT * txt[j]), 3)
        db.set_themes(r["id"], themes)
    print(f"Theme scores saved for {len(rows)} spots ({len(texted)} used scraped text).")


if __name__ == "__main__":
    build_theme_scores()
