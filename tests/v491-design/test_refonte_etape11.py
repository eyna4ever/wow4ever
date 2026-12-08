"""Étape 11 : optimisation (ressources, a11y, pas de régression fonctionnelle)."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
DESIGN = (WIKI / "wk-design.css").read_text(encoding="utf-8")
ENCY = (WIKI / "wk-ency.css").read_text(encoding="utf-8")
ATLAS = (WIKI / "wk-atlas.mjs").read_text(encoding="utf-8")
SITEMAP = (WIKI / "sitemap.xml").read_text(encoding="utf-8")
ROBOTS = (WIKI / "robots.txt").read_text(encoding="utf-8")


class Elite11Optimisation(unittest.TestCase):
    def test_css_injected_only_when_needed(self):
        self.assertIn('classList.contains("wk-elite-ency")', HEADER)
        self.assertIn(".v39-layout.is-entry", HEADER)
        self.assertRegex(HEADER, r"wk-ency\.css\?v=[0-9a-z]+")  # repli sans wk-site.css
        self.assertIn('link[href*="wk-site.css"]', HEADER)
        # décoratif : plus de preload / fetchpriority high du panorama
        self.assertNotIn("preload.as = 'image'", HEADER)
        self.assertIn("'wk-header-panorama-img', 'low'", HEADER)
        # design porte désormais recherche/raretés/tableaux
        self.assertIn("Recherche overlay (toutes les pages)", DESIGN)
        self.assertIn(".wk-table-wrap", DESIGN)
        self.assertIn(".wk-rarity-rare", DESIGN)
        self.assertIn("prefers-reduced-motion", DESIGN)
        self.assertIn("65.6px", DESIGN)
        # ency.css ne reduplique plus le bloc recherche global
        self.assertNotIn("/* —— Recherche overlay (toutes les pages) —— */", ENCY)

    def test_cache_tokens_and_positions_compat(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn("wk-header.js?v=491e38", home)
        self.assertIn("wk-site.css?v=491e38", home)
        self.assertIn("const VER = '491e16'", ATLAS)
        self.assertIn("positions-forever-491e16", ATLAS)
        self.assertIn("const SEARCH_V = '491e38'", HEADER)
        self.assertIn("Sitemap: https://wowkipedia.com/sitemap.xml", ROBOTS)
        self.assertTrue(SITEMAP.strip().startswith("<?xml") or "<urlset" in SITEMAP)

    def test_seo_csp_not_loosened_on_home(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn('rel="canonical"', home)
        self.assertIn("hreflang", home)
        self.assertNotIn("cdn.", home)
        self.assertNotIn("googleapis", home)
        self.assertNotIn("style=", home.split("<body", 1)[1][:200] if "<body" in home else "")

    def test_reduced_motion_on_feature_sheets(self):
        for name in ("wk-tools.css", "wk-armory.css", "wk-atlas.css", "wk-map.css"):
            text = (WIKI / name).read_text(encoding="utf-8")
            self.assertIn("prefers-reduced-motion", text, name)
        forum = (ROOT / "community/static/wk-forum.css").read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion", forum)

    def test_existing_functions_still_wired(self):
        header = HEADER
        self.assertIn("wk-search", header)
        self.assertIn("searchCatalog", header)
        self.assertIn("wk-leveling.mjs?v=491e37", header)
        self.assertIn("wk-talents.mjs?v=491e37", header)
        self.assertIn("wk-crafting.mjs?v=491e37", header)
        self.assertIn("wk-atlas.mjs?v=491e38", header)
        self.assertIn('id="wk-lvl-root"', (WIKI / "fr/guides/generateur-de-leveling/index.html").read_text(encoding="utf-8"))
        self.assertIn('id="wk-tal-root"', (WIKI / "fr/guides/simulateur-de-talents/index.html").read_text(encoding="utf-8"))
        self.assertIn('id="wk-atlas-root"', (WIKI / "fr/guides/atlas-mondial/index.html").read_text(encoding="utf-8"))
        forum = (ROOT / "community/templates/forum.html").read_text(encoding="utf-8")
        self.assertIn("wk-forum", forum.lower() + "forum")

    def test_home_does_not_link_ency_or_fiche_css(self):
        for rel in ("fr/index.html", "en/index.html", "fr/sources-et-licences/index.html", "fr/guides/armurerie/index.html"):
            t = (WIKI / rel).read_text(encoding="utf-8")
            self.assertNotIn("wk-ency.css", t, rel)
            self.assertNotIn("wk-fiche.css", t, rel)


if __name__ == "__main__":
    unittest.main()
