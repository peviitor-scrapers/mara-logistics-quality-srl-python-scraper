import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import scraper

CONTENT = """
<div class="elementor-tabs-wrapper" role="tablist">
  <div id="elementor-tab-title-7621" class="elementor-tab-title elementor-tab-desktop-title" aria-selected="true" data-tab="1">Referent Customer</div>
  <div id="elementor-tab-title-7622" class="elementor-tab-title elementor-tab-desktop-title" data-tab="2"><span>Sofer &amp; curier</span></div>
</div>
<div id="elementor-tab-title-7621" class="elementor-tab-title elementor-tab-mobile-title" data-tab="1">Referent Customer</div>
"""


class TestFindJobs(unittest.TestCase):
    def test_finds_desktop_tabs_only(self):
        jobs = scraper.find_jobs(CONTENT)
        self.assertEqual(len(jobs), 2)

    def test_cleans_title(self):
        jobs = scraper.find_jobs(CONTENT)
        self.assertEqual(jobs[0], ("elementor-tab-title-7621", "Referent Customer"))
        self.assertEqual(jobs[1][1], "Sofer & curier")

    def test_no_jobs(self):
        self.assertEqual(scraper.find_jobs("<p>Nu avem pozitii deschise</p>"), [])


class TestBuildJob(unittest.TestCase):
    def test_fields(self):
        job = scraper.build_job("elementor-tab-title-7621", "Referent Customer")
        self.assertEqual(job["url"], "https://maralogistics.ro/pozitii-disponibile/#elementor-tab-title-7621")
        self.assertEqual(job["cif"], "26214199")
        self.assertEqual(job["status"], "scraped")
        self.assertEqual(job["location"], ["Cernica"])
        self.assertRegex(job["date"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


if __name__ == "__main__":
    unittest.main()
