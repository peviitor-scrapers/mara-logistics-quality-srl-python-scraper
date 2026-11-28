"""Scraper for MARA LOGISTICS QUALITY S.R.L. (CIF 26214199) jobs from maralogistics.ro."""

import html
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone

CIF = "26214199"
COMPANY = "MARA LOGISTICS QUALITY S.R.L."
CAREERS_URL = "https://maralogistics.ro/pozitii-disponibile/"
# WordPress REST API for the careers page (page id 3625)
PAGE_API_URL = "https://maralogistics.ro/wp-json/wp/v2/pages/3625"
UPLOAD_URL = "https://api.peviitor.ro/v1/scraper/jobs/upload/"
USER_AGENT = "mara-logistics-quality-srl-python-scraper"
# The ads do not state a city; the main office is in Cernica (the other office is in Cluj-Napoca)
LOCATION = ["Cernica"]

# Every job is an Elementor tab: <div id="elementor-tab-title-7621" class="elementor-tab-title ...">Title</div>
JOB_TAB_PATTERN = r'<div id="(elementor-tab-title-\d+)" class="elementor-tab-title elementor-tab-desktop-title"[^>]*>(.*?)</div>'


def fetch_html(url):
    """Download a web page and return it as text."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    response = urllib.request.urlopen(request, timeout=60).read()
    return response.decode("utf-8")


def fetch_page():
    """Download the careers page from the WordPress API."""
    return json.loads(fetch_html(PAGE_API_URL))


def find_jobs(content):
    """Return (tab_id, title) for every job tab on the page."""
    jobs = []
    for tab_id, raw_title in re.findall(JOB_TAB_PATTERN, content, flags=re.DOTALL):
        title = html.unescape(re.sub(r"<[^>]+>", "", raw_title)).strip()
        if title:
            jobs.append((tab_id, title))
    return jobs


def build_job(tab_id, title):
    """Convert one job tab into the peviitor format."""
    return {
        # The page has no link per job, so the tab anchor makes each URL unique.
        "url": CAREERS_URL + "#" + tab_id,
        "title": title,
        "company": COMPANY,
        "cif": CIF,
        "location": LOCATION,
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": "scraped",
    }


def upload(jobs):
    """Send the jobs to peviitor and return the API's answer."""
    body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        UPLOAD_URL,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    return urllib.request.urlopen(request, timeout=60).read().decode("utf-8")


def main():
    page = fetch_page()
    print("Page last modified:", page.get("modified"))

    peviitor_jobs = [build_job(tab_id, title) for tab_id, title in find_jobs(page["content"]["rendered"])]

    print("Valid:", len(peviitor_jobs))
    print(json.dumps(peviitor_jobs, indent=2, ensure_ascii=False))

    if "--upload" in sys.argv:
        if peviitor_jobs:
            print("Uploading...")
            print(upload(peviitor_jobs))
        else:
            print("No valid jobs - nothing to upload.")
    else:
        print("DRY RUN - nothing was sent. Run with --upload to send the jobs.")


if __name__ == "__main__":
    main()
