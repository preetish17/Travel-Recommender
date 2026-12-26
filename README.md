# Wayfinder v3 - tourist spots on a map

## First-time setup (in a NEW folder)
1. Open this folder in VS Code and open the terminal (Ctrl+`).
2. `pip install -r requirements.txt`
3. `python build.py`      (collects the spots, climate and text: about 10-20 minutes)
4. `python evaluate.py`   (optional: prints sample results for your report)
5. `python app.py`        (opens the app in your browser)

## If build.py stops halfway
Run `python build.py` again. Every finished step is cached in the `data` folder, so it continues where it stopped.
You can also run the steps one by one: `python discover.py`, `python climate.py`, `python scrape.py`, `python nlp.py`.
<br>
<img width="1014" height="554" alt="image" src="https://github.com/user-attachments/assets/a7cdee3b-7775-4b21-85c3-36fcc7111a8d" />
</br>


## Files
- config.py      area, weather stations and costs, starting points, categories
- discover.py    finds real tourist spots from OpenStreetMap (Overpass API)
- climate.py     5-year weather history per station (Open-Meteo API)
- scrape.py      scrapes Wikipedia pages with BeautifulSoup (and looks up pages through the Wikidata API)
- nlp.py         TF-IDF theme scores
- recommender.py scoring and ranking
- app.py         Flask REST API (spots, forecast, photo, OSRM road distance)
- templates/index.html  the map interface
