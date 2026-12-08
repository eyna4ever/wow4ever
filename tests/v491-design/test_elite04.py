"""elite-04: version catalog/search JSON fetches (?v=491e07) and make Gamon clicks land on the anchor."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
TOKEN = "491e37"  # étape 22 : feuille unique wk-site.css et en-tête
PAGE_TOKEN = "491e38"  # étape 23 : wk-site.css, wk-header.js, wk-atlas.mjs (lots A, B, Atlas)
DATA_TOKEN = "491e07"  # données de recherche/carte (catalogue, donnees.json) : jeton propre, inchangé
HEADER = WIKI / "wk-header.js"
CATALOG = WIKI / "wk-search-catalog.mjs"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
NODE_PLAYWRIGHT = Path("/tmp/pw-elite04/node_modules/playwright-core")


class Elite04SearchCacheAndAnchor(unittest.TestCase):
    def test_token_current(self):
        html = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn(f"wk-header.js?v={PAGE_TOKEN}", html)
        self.assertIn(f"wk-site.css?v={PAGE_TOKEN}", html)
        self.assertNotIn("491e04", html)

    def test_catalog_fetch_urls_are_versioned(self):
        src = CATALOG.read_text(encoding="utf-8")
        self.assertRegex(src, r"const TOKEN = '[0-9a-z]+'")  # catalogue versionné par son propre jeton
        # Lot A (FICHE-01) : jeton TOKEN par défaut, empreinte propre à chaque fragment sinon.
        self.assertIn("function catalogURL(path, revision = TOKEN)", src)
        self.assertIn("url.searchParams.set('v', revision)", src)
        self.assertIn("catalog-v49.json", src)
        self.assertNotIn("491e04", src)

    def test_search_json_fetches_are_versioned(self):
        src = HEADER.read_text(encoding="utf-8")
        self.assertRegex(src, r"const SEARCH_V = '[0-9a-z]+'")  # index de recherche versionné par son propre jeton
        self.assertIn("searchAsset('search-index.json')", src)
        self.assertIn("searchAsset(`search-detail-${lang}.json`)", src)
        self.assertIn("searchAsset('search-relations.json')", src)
        self.assertIn("searchAsset('search-synonyms.json')", src)
        self.assertRegex(src, r"wk-search-catalog\.mjs\?v=[0-9a-z]+")
        self.assertNotIn("new URL('search-index.json', import.meta.url)", src)
        self.assertNotIn("491e04", src)

    def test_catalog_click_closes_overlay_and_reveals(self):
        src = HEADER.read_text(encoding="utf-8")
        self.assertIn("onSearchResultClick", src)
        self.assertIn("cbox.addEventListener('click', onSearchResultClick)", src)
        self.assertIn("closeSearch()", src)
        self.assertIn("reveal()", src)
        self.assertIn("node.tagName === 'DETAILS'", src)
        self.assertIn("scrollIntoView", src)

    def test_gamon_targets_exist(self):
        ga = (WIKI / "assets/search/v49/ga.json").read_text(encoding="utf-8")
        self.assertIn("fr/guides/atlas-mondial/?", ga)
        self.assertIn("z=orgrimmar", ga)
        self.assertIn("m=npc%3A6466", ga)
        for rel in ("fr/zones/orgrimmar/index.html", "en/zones/orgrimmar/index.html"):
            html = (WIKI / rel).read_text(encoding="utf-8")
            self.assertIn('id="npc-6466"', html)

    def test_playwright_clicks_gamon_fr_en_desktop_mobile(self):
        if not Path(CHROME).is_file():
            self.skipTest("Google Chrome is not installed")
        if not (NODE_PLAYWRIGHT / "package.json").is_file():
            self.skipTest("playwright-core is not installed at /tmp/pw-elite04")
        script = Path(__file__).with_name("gamon_playwright.mjs")
        env = os.environ.copy()
        env["NODE_PATH"] = str(NODE_PLAYWRIGHT.parent)
        env["CHROME"] = CHROME
        proc = subprocess.run(
            ["node", str(script), str(WIKI), CHROME],
            cwd=str(script.parent),
            env=env,
            capture_output=True,
            text=True,
            timeout=180,
        )
        if proc.returncode != 0:
            self.fail(proc.stdout + "\n" + proc.stderr)
        self.assertIn("ALL GAMON PLAYWRIGHT CASES PASSED", proc.stdout)


if __name__ == "__main__":
    unittest.main()
