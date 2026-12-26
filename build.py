"""Run all the data steps in order:  python build.py"""
import climate
import discover
import nlp
import scrape

print("\n=== 1/4  Finding tourist spots (Overpass API) ===")
discover.main()
print("\n=== 2/4  Collecting climate (Open-Meteo API) ===")
climate.main()
print("\n=== 3/4  Scraping Wikipedia pages ===")
scrape.main()
print("\n=== 4/4  Scoring themes (TF-IDF) ===")
nlp.build_theme_scores()
print("\nDone. Start the app with:  python app.py")
