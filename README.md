# MARA LOGISTICS QUALITY S.R.L. - Python scraper

Scraper for the jobs of **MARA LOGISTICS QUALITY S.R.L.** (CIF 26214199, brand MaRa Logistics) published on
https://maralogistics.ro/pozitii-disponibile/

## How it works
1. Downloads the careers page through the WordPress REST API (`/wp-json/wp/v2/pages/3625`).
2. Every job is an Elementor tab; the scraper reads the tab titles.
3. The page has no separate link per job, so each job URL is the careers page plus the tab anchor.
4. Converts the jobs to the peviitor format and, with `--upload`, sends them to the peviitor API.

The ads do not state a city, so `location` is the main office: Cernica (Ilfov).

## Run
    python scraper.py            # dry run, prints the jobs
    python scraper.py --upload   # sends the jobs to peviitor

## Tests
    python -m unittest discover tests -v
