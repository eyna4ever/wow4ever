"""Recherche → Atlas : positions forever-db (GPL-3.0), aucun pion inventé, brouillon communautaire non affiché."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX = ROOT / "wiki/assets/atlas/positions-forever-491e16/index.json"
ATLAS_JS = ROOT / "wiki/wk-atlas.mjs"
WIKI = ROOT / "wiki"


class PositionsAtlas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads(INDEX.read_text(encoding="utf-8"))

    def test_manifest_is_forever_db_gpl3(self):
        d = self.index
        self.assertEqual(d["publication"], "forever-db-gpl3")
        self.assertEqual(d["source"], "forever-db")
        self.assertEqual(d["licence"], "GPL-3.0")
        self.assertEqual(d["confidence_default"], "forever-db")
        self.assertIn("foreverfraddons/forever-db", d["source_repo"])
        self.assertGreaterEqual(d["counts"]["entities"], 15000)
        self.assertGreaterEqual(d["counts"]["points"], 100000)
        self.assertEqual(d["counts"]["by_kind"]["npc"], 8712)
        self.assertEqual(d["counts"]["by_kind"]["object"], 6572)
        self.assertEqual(d["counts"]["maps_with_points"], 49)
        self.assertIn("ile-de-zephras", d["counts"]["maps_without_points"])

    def test_community_draft_is_not_served_or_loaded(self):
        self.assertFalse((WIKI / "assets/atlas/positions-491e15.json").exists())
        self.assertFalse((WIKI / "assets/atlas/draft-community").exists())
        js = ATLAS_JS.read_text(encoding="utf-8")
        self.assertNotIn("positions-491e15.json", js)
        self.assertNotIn("draft-requires-oui", js)
        home_fr = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        home_en = (WIKI / "en/index.html").read_text(encoding="utf-8")
        header = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        for text in (home_fr, home_en, header):
            self.assertNotIn("positions-forever-491e16", text)
            self.assertNotIn("positions-491e15", text)

    def test_gamon_has_forever_db_points_in_orgrimmar(self):
        maps = self.index["entities"]["npc:6466"]
        self.assertEqual(maps, [1454])
        chunk = json.loads((INDEX.parent / "1454.json").read_text(encoding="utf-8"))
        rec = chunk["entities"]["npc:6466"]
        self.assertEqual(rec["source"], "forever-db")
        self.assertEqual(rec["confidence"], "forever-db")
        self.assertEqual(len(rec["locations"]), 3)
        for loc in rec["locations"]:
            self.assertEqual(loc["map"], 1454)
            self.assertEqual(loc["zone"], "orgrimmar")
            self.assertEqual(loc["source"], "forever-db")
            self.assertTrue(0 <= loc["x"] <= 100)
            self.assertTrue(0 <= loc["y"] <= 100)
        pts = {(loc["x"], loc["y"]) for loc in rec["locations"]}
        self.assertIn((54.0, 68.0), pts)

    def test_swiftbite_and_broken_barrel(self):
        rec = json.loads((INDEX.parent / "1429.json").read_text(encoding="utf-8"))["entities"]["npc:100"]
        self.assertEqual(len(rec["locations"]), 5)
        self.assertTrue(all(L["map"] == 1429 and L["source"] == "forever-db" for L in rec["locations"]))
        barrel = json.loads((INDEX.parent / "1436.json").read_text(encoding="utf-8"))["entities"]["object:36"]
        self.assertEqual(barrel["kind"], "object")
        self.assertEqual(barrel["locations"], [
            {"map": 1436, "zone": "marche-de-l-ouest", "x": 40.5, "y": 47.8, "source": "forever-db"}
        ])

    def test_no_default_or_out_of_range_points(self):
        for path in INDEX.parent.glob("[0-9]*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            for mid, rec in data["entities"].items():
                self.assertTrue(rec["locations"], mid)
                for loc in rec["locations"]:
                    self.assertIsNotNone(loc["x"], mid)
                    self.assertIsNotNone(loc["y"], mid)
                    self.assertGreaterEqual(loc["x"], 0, mid)
                    self.assertLessEqual(loc["x"], 100, mid)
                    self.assertGreaterEqual(loc["y"], 0, mid)
                    self.assertLessEqual(loc["y"], 100, mid)
                    self.assertEqual(loc["source"], "forever-db", mid)

    def test_atlas_module_wires_forever_db_focus(self):
        js = ATLAS_JS.read_text(encoding="utf-8")
        self.assertIn("positions-forever-491e16/index.json", js)
        self.assertIn("applySearchFocus", js)
        self.assertIn("focusViewOnLocations", js)
        self.assertIn("Source : forever-db (GPL-3.0).", js)
        self.assertIn("showFocusFallback", js)
        self.assertIn("491e16", js)
        self.assertIn("'forever-db': 'Source : forever-db (GPL-3.0).'", js)
        self.assertIn("statusLabel(rec.status", js)

    def test_sources_pages_credit_forever_db_and_stay_noindex(self):
        fr = (WIKI / "fr/sources-et-licences/index.html").read_text(encoding="utf-8")
        en = (WIKI / "en/sources-and-licences/index.html").read_text(encoding="utf-8")
        for text in (fr, en):
            self.assertIn('name="robots" content="noindex,nofollow"', text)
            self.assertIn("https://github.com/foreverfraddons/forever-db", text)
            self.assertIn("GPL", text)
            self.assertIn("positions-forever-db.json.gz", text)
            self.assertIn("LICENSE-DATA.txt", text)
        self.assertTrue((INDEX.parent / "LICENSE-DATA.txt").is_file())
        self.assertTrue((INDEX.parent / "positions-forever-db.json.gz").is_file())
        self.assertIn("Positions de l’Atlas (forever-db)", fr)
        self.assertIn("Atlas positions (forever-db)", en)

    def test_search_catalog_still_routes_to_atlas(self):
        header = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        self.assertIn("midFromIndexId", header)
        self.assertIn("atlasHref", header)
        cat = (WIKI / "wk-search-catalog.mjs").read_text(encoding="utf-8")
        self.assertIn("ATLAS_FOCUS_TYPES", cat)
        self.assertIn("buildAtlasHref", cat)

    def test_index_weight_stays_reasonable(self):
        self.assertLess(INDEX.stat().st_size, 600_000)
        # no single zone chunk should approach a multi-megabyte homepage budget
        for path in INDEX.parent.glob("[0-9]*.json"):
            self.assertLess(path.stat().st_size, 1_200_000, path.name)


    def test_complete_refonte_keeps_positions_and_elite_tokens(self):
        """Paquet complet : thème elite (491e21) + données/hooks positions 491e16. Catalogue JSON inchangé (TOKEN 491e07)."""
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        atlas = (WIKI / "fr/guides/atlas-mondial/index.html").read_text(encoding="utf-8")
        header = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        cat = (WIKI / "wk-search-catalog.mjs").read_text(encoding="utf-8")
        self.assertIn("wk-header.js?v=491e37", home)
        self.assertIn("wk-site.css?v=491e37", home)
        self.assertIn("wk-density.js", home)
        self.assertIn("wk-site.css?v=491e37", atlas)
        self.assertRegex(header, r"from '\./wk-search-catalog\.mjs\?v=[0-9a-z]+")  # catalogue versionné, jeton propre
        self.assertIn("from './ui-core.mjs?v=491e07'", header)
        self.assertIn("import('./wk-atlas.mjs?v=491e37')", header)
        self.assertIn("SEARCH_V = '491e08'", header)
        self.assertRegex(cat, r"const TOKEN = '[0-9a-z]+'")  # données du catalogue : jeton propre
        self.assertIn("const ELITE_HEADER_ART = true", header)
        self.assertIn("if (!ELITE_HEADER_ART) return", header)
        self.assertTrue((WIKI / "wk-density.js").is_file())
        self.assertTrue((WIKI / "wk-search-positions.css").is_file())
        self.assertIn("wk-search-positions.css?v=491e16", header)
        self.assertNotIn("<style", header)
        atlas_js = (WIKI / "wk-atlas.mjs").read_text(encoding="utf-8")
        self.assertIn("const VER = '491e16'", atlas_js)
        self.assertIn("wk-map.js?v=491e37", atlas_js)


if __name__ == "__main__":
    unittest.main()
