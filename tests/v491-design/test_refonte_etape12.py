"""Étape 12 : greffe positions 491e16 sur la refonte, drapeau d’art, pas d’invention."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
APP = (ROOT / "community/app.py").read_text(encoding="utf-8")
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
ATLAS = (WIKI / "wk-atlas.mjs").read_text(encoding="utf-8")
CAT = (WIKI / "wk-search-catalog.mjs").read_text(encoding="utf-8")


class RefonteEtape12(unittest.TestCase):
    def test_positions_dataset_is_present(self):
        d = WIKI / "assets/atlas/positions-forever-491e16"
        self.assertTrue((d / "index.json").is_file())
        self.assertTrue((d / "LICENSE-DATA.txt").is_file())
        self.assertTrue((d / "positions-forever-db.json.gz").is_file())
        idx = json.loads((d / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(idx["source"], "forever-db")
        self.assertEqual(idx["licence"], "GPL-3.0")
        self.assertGreaterEqual(idx["counts"]["entities"], 15000)
        self.assertFalse((WIKI / "assets/atlas/positions-491e15.json").exists())
        self.assertFalse((WIKI / "assets/atlas/draft-community").exists())

    def test_header_hooks_and_art_flag_default_on(self):
        self.assertIn("const ELITE_HEADER_ART = true", HEADER)
        self.assertIn("if (!ELITE_HEADER_ART) return", HEADER)
        self.assertIn("function midFromIndexId", HEADER)
        self.assertIn("function retargetToAtlas", HEADER)
        self.assertIn("function ficheLink", HEADER)
        self.assertRegex(HEADER, r"from '\./wk-search-catalog\.mjs\?v=[0-9a-z]+")
        self.assertIn("import('./wk-atlas.mjs?v=491e38')", HEADER)
        self.assertIn("wk-search-positions.css?v=491e16", HEADER)
        self.assertNotIn("<style", HEADER)
        # le forum continue d’ignorer l’art d’en-tête
        self.assertIn("body.community", HEADER)

    def test_catalog_and_atlas_keep_491e16_data_token(self):
        self.assertIn("ATLAS_FOCUS_TYPES", CAT)
        self.assertIn("buildAtlasHref", CAT)
        self.assertRegex(CAT, r"const TOKEN = '[0-9a-z]+'")  # données du catalogue : jeton propre
        self.assertIn("const VER = '491e16'", ATLAS)
        self.assertIn("positions-forever-491e16/index.json", ATLAS)
        self.assertIn("applySearchFocus", ATLAS)
        self.assertIn("Source : forever-db (GPL-3.0).", ATLAS)
        self.assertIn("wk-map.js?v=491e37", ATLAS)
        self.assertNotIn("positions-491e15", ATLAS)

    def test_sources_credit_and_noindex(self):
        fr = (WIKI / "fr/sources-et-licences/index.html").read_text(encoding="utf-8")
        en = (WIKI / "en/sources-and-licences/index.html").read_text(encoding="utf-8")
        for text in (fr, en):
            self.assertIn('name="robots" content="noindex,nofollow"', text)
            self.assertIn("foreverfraddons/forever-db", text)
            self.assertIn("positions-forever-491e16", text)
        self.assertIn("Positions de l’Atlas (forever-db)", fr)
        self.assertIn("Atlas positions (forever-db)", en)

    def test_csp_seo_sitemap_untouched_in_this_step(self):
        # pas de fichier Caddy dans cette branche de validation
        self.assertFalse((ROOT / "Caddyfile").exists())
        robots = (WIKI / "robots.txt").read_text(encoding="utf-8")
        sitemap = (WIKI / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("wowkipedia.com", robots)
        self.assertIn("sitemap.xml", robots)
        self.assertNotIn("/fr/guides/armurerie/", sitemap)
        self.assertNotIn("/en/guides/armory/", sitemap)

    def test_community_serves_forum_theme_and_positions_css(self):
        self.assertIn("'wk-search-positions.css'", APP)
        self.assertIn("'wk-elite-shell.js'", APP)
        self.assertIn("'wk-theme-global.css'", APP)
        self.assertIn("cat_counts", APP)
        self.assertTrue((ROOT / "community/static/wk-forum.css").is_file())
        base = (ROOT / "community/templates/base.html").read_text(encoding="utf-8")
        # étape 22 : le forum charge la feuille unique wk-site.css (section forum), plus wk-forum.css
        self.assertIn("wk-site.css?v=491e37", base)
        self.assertNotIn("wk-forum.css", base)
        self.assertIn("wk-ds-shell", base)
        self.assertIn("wk-density.js", base)
        self.assertIn("wk-header.js?v=491e37", base)

    def test_no_invented_endpoints_or_blizzard_password(self):
        armory = (WIKI / "wk-armory-core.mjs").read_text(encoding="utf-8")
        flag = json.loads((WIKI / "wk-armory-flag.json").read_text(encoding="utf-8"))
        self.assertFalse(flag.get("enabled"))
        self.assertNotIn("blizzard.com", armory)
        self.assertNotIn("battle.net", armory)
        self.assertNotIn("password", armory.lower())


if __name__ == "__main__":
    unittest.main()
