"""Étape 13 : chrome de navigation partagé, sans donnée inventée, CSP/SEO inchangés."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
NAV = (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8")
CSS = (WIKI / "wk-nav-v13.css").read_text(encoding="utf-8")
APP = (ROOT / "community/app.py").read_text(encoding="utf-8")


class RefonteEtape13(unittest.TestCase):
    def test_shared_module_is_versioned_and_loaded(self):
        self.assertIn("import('./wk-nav-v13.js?v=491e30')", HEADER)
        self.assertIn("const VER = '491e30'", NAV)
        self.assertIn("wk-nav-v13.css?v=", NAV)
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn("wk-header.js?v=491e34", home)
        self.assertIn("wk-header.js?v=491e34", (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8"))

    def test_rail_pref_and_keyboard(self):
        self.assertIn("localStorage", NAV)
        self.assertIn("wk-rail", NAV)
        self.assertIn("ArrowDown", NAV)
        self.assertIn("Escape", NAV)
        self.assertIn("min-height: 44px", CSS)
        self.assertIn("@media (max-width: 899px)", CSS)
        self.assertIn("@media (min-width: 2560px)", CSS)
        self.assertNotIn("gamepad", CSS.lower())
        self.assertNotIn("gamepad", NAV.lower())

    def test_no_outland_invented_and_no_fake_levels(self):
        self.assertNotIn("Outreterre", NAV)
        self.assertNotIn("Outland", NAV)
        self.assertNotIn("1-15", NAV)
        self.assertNotIn("1 – 15", NAV)
        self.assertIn("eastern-kingdoms", NAV)
        self.assertIn("kalimdor", NAV)
        self.assertIn("atlas-data.json", NAV)

    def test_armory_stays_disabled(self):
        self.assertIn("Armurerie (préparation)", NAV)
        self.assertIn("btn.disabled = true", NAV)
        sm = (WIKI / "sitemap.xml").read_text(encoding="utf-8")
        self.assertNotIn("/fr/guides/armurerie/", sm)
        self.assertIn('name="robots" content="noindex,nofollow"', (WIKI / "fr/guides/armurerie/index.html").read_text(encoding="utf-8"))

    def test_csp_and_community_allowlist(self):
        self.assertFalse((ROOT / "Caddyfile").exists())
        self.assertIn("'wk-nav-v13.js'", APP)
        self.assertIn("'wk-nav-v13.css'", APP)
        self.assertIn("midFromIndexId", HEADER)
        self.assertIn("retargetToAtlas", HEADER)
        self.assertIn("SEARCH_V = '491e08'", HEADER)
        self.assertNotIn("<style", HEADER)

    def test_footer_independence_untouched(self):
        home = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn("Site indépendant et non officiel de Blizzard Entertainment", home)
        duro = (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8")
        # existing Durotar content must remain
        self.assertIn("id=\"carte-interactive\"", duro)
        self.assertIn("id=\"page-title\"", duro)

    def test_etape13b_density_and_honest_card(self):
        self.assertIn("function relocateDensity", NAV)
        self.assertIn("wk-v13-density-slot", NAV)
        self.assertIn("wanted = /^(Continent|Type|Localisation|Continent|Type|Location)$/i", NAV)
        # Étape 13d : ces libellés sont désormais affichés seulement s'ils sont sourcés (zones-meta).
        self.assertIn("data/zones-meta.json", NAV)
        self.assertNotIn("1-15", NAV)
        self.assertNotIn("1 – 15", NAV)
        self.assertIn("overflow-x: hidden", CSS)
        self.assertNotIn("gamepad", CSS.lower())
        self.assertNotIn("Outreterre", NAV)

    def test_etape13c_vestiges_poster_and_centered_nav(self):
        self.assertIn("function compactMapFilters", NAV)
        self.assertIn("wk-v13-map-legend", NAV)
        self.assertIn("wk-v13-map-legend", CSS)
        self.assertIn(".wk-v13-flyout[hidden]", CSS)
        self.assertIn("justify-content: center !important", CSS)
        self.assertIn("border-radius: 14px", CSS)
        self.assertNotIn("Outreterre", NAV)
        self.assertNotIn("gamepad", NAV.lower())

    def test_etape13d_zones_meta_is_sourced_and_forever_only(self):
        import json, re, subprocess, sys
        meta_path = WIKI / "data/zones-meta.json"
        self.assertTrue(meta_path.is_file())
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        self.assertEqual(meta["version"], "491e27")
        self.assertIn("GPL-3.0", meta["forever_db"]["licence"])
        self.assertIn("build_zones_meta.py", meta["method"]["fr"])
        forbidden = re.compile(
            r"Outreterre|\bOutland\b|Hellfire Peninsula|Zangarmarsh|Nagrand|"
            r"Utgarde|\\bWrath\\b|Firelands|Molten Front|Brawl'gar|Dragon Soul|"
            r"Well of Eternity|Culling of Stratholme",
            re.I,
        )
        blob = json.dumps(meta, ensure_ascii=False)
        self.assertIsNone(forbidden.search(blob), forbidden.search(blob).group(0) if forbidden.search(blob) else "")
        self.assertGreaterEqual(len(meta["zones"]), 50)
        for zid, z in meta["zones"].items():
            for fld in ("faction", "capital", "type", "continent"):
                if fld in z:
                    self.assertTrue(z[fld].get("source"), f"{zid}.{fld} sans source")
            if "level_min" in z:
                self.assertLessEqual(z["level_min"], z["level_max"], zid)
                self.assertTrue(z.get("level_source"), f"{zid} level sans source")
            for place in z.get("key_places") or []:
                self.assertTrue(place.get("source"), f"{zid} lieu sans source")
                self.assertIsNone(forbidden.search(place["en"] + place["fr"]))
        duro = meta["zones"]["durotar"]
        self.assertEqual(duro["faction"]["id"], "horde")
        self.assertEqual(duro["level_min"], 1)
        self.assertGreaterEqual(duro["level_max"], 10)
        self.assertLessEqual(duro["level_max"], 16)
        self.assertEqual(duro["capital"]["id"], "orgrimmar")
        elw = meta["zones"]["foret-d-elwynn"]
        self.assertEqual(elw["faction"]["id"], "alliance")
        self.assertEqual(elw["capital"]["id"], "hurlevent")
        # capital cities must not invent a level range
        self.assertNotIn("level_min", meta["zones"]["orgrimmar"])
        self.assertIn("function applyZoneMeta", NAV)
        self.assertIn("data/zones-meta.json", NAV)
        self.assertIn("'data/zones-meta.json'", APP)
        sources = (WIKI / "fr/sources-et-licences/index.html").read_text(encoding="utf-8")
        self.assertIn("noindex", sources)
        self.assertIn("zones-meta.json", sources)
        self.assertIn("GNU GPL v3", sources)
        self.assertIn("build_zones_meta.py", sources)
        self.assertNotIn("gamepad", NAV.lower())

    def test_etape13e_map_fill_compact_places_and_enriched_meta(self):
        import json, re
        self.assertIn("function fitZoneMap", NAV)
        self.assertIn("Voir tous les lieux", NAV)
        self.assertIn("See all locations", NAV)
        self.assertIn("aspect-ratio: 1002 / 668", CSS)
        self.assertIn("function applyZonePlaces", NAV)
        # later 13e rules must cancel the earlier forced 18rem/26rem/36rem heights
        self.assertIn("Étape 13e", CSS)
        self.assertIn("min-height: 0 !important", CSS)
        self.assertIn("height: auto !important", CSS)
        self.assertIn("aspect-ratio: 1002 / 668", CSS)
        meta = json.loads((WIKI / "data/zones-meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["version"], "491e27")
        blob = json.dumps(meta, ensure_ascii=False)
        self.assertNotIn("Marshal's Stand", blob)
        self.assertNotIn("Wowhead", blob)
        self.assertIn("Classic_zones", meta["method"]["fr"])
        for zid, z in meta["zones"].items():
            for fld in ("faction", "capital", "hub", "type", "continent"):
                if fld in z:
                    self.assertTrue(z[fld].get("source"), f"{zid}.{fld} sans source")
            fac = z.get("faction") or {}
            if fac.get("id") == "contested":
                src = (fac.get("source") or "") + " " + (fac.get("en") or "")
                self.assertRegex(src, r"Contested", msg=f"{zid} Contestée sans source explicite")
            if "level_min" in z:
                self.assertLessEqual(z["level_min"], z["level_max"], zid)
            for place in z.get("key_places") or []:
                self.assertTrue(place.get("source"), f"{zid} lieu sans source")
                if place.get("summary"):
                    self.assertTrue(place["summary"].get("source") or place.get("source"), f"{zid} résumé sans source")
        duro = meta["zones"]["durotar"]
        self.assertEqual(duro["faction"]["id"], "horde")
        self.assertEqual(duro["capital"]["id"], "orgrimmar")
        self.assertEqual((duro.get("hub") or {}).get("en"), "Razor Hill")
        elw = meta["zones"]["foret-d-elwynn"]
        self.assertEqual(elw["capital"]["id"], "hurlevent")
        self.assertRegex((elw.get("hub") or {}).get("en") or "", r"Goldshire")
        tel = meta["zones"]["teldrassil"]
        self.assertEqual(tel["capital"]["en"], "Darnassus")
        self.assertEqual(tel["faction"]["id"], "alliance")
        ash = meta["zones"]["orneval"]
        self.assertEqual(ash["faction"]["id"], "contested")
        self.assertIn("Contested", ash["faction"]["source"])
        self.assertEqual((ash.get("hub") or {}).get("en"), "Astranaar")
        self.assertNotIn("faction", meta["zones"]["shen-dralas"])
        self.assertNotIn("faction", meta["zones"]["mont-hyjal"])
        sources = (WIKI / "fr/sources-et-licences/index.html").read_text(encoding="utf-8")
        self.assertIn("noindex", sources)
        self.assertIn("Classic zones", sources)
        self.assertIn("CC BY-SA", sources)
        self.assertIn("warcraft.wiki.gg", sources)
        self.assertIn("Wowhead n'est pas utilisé", sources)
        sources_en = (WIKI / "en/sources-and-licences/index.html").read_text(encoding="utf-8")
        self.assertIn("noindex", sources_en)
        self.assertIn("CC BY-SA", sources_en)
        self.assertNotIn("gamepad", NAV.lower())
        self.assertNotIn("gamepad", CSS.lower())


    def test_etape13f_responsive_tables_crumbs_and_grid(self):
        self.assertIn("function enhanceTables", NAV)
        self.assertIn("function refreshTableMode", NAV)
        self.assertIn("wk-v13-is-cards", NAV)
        self.assertIn("wk-v13-table-hint", NAV)
        self.assertIn("wk-v13-is-cards", CSS)
        self.assertIn("Faites glisser latéralement", NAV)
        self.assertIn("Étape 13f", CSS)
        self.assertIn("min-width: 768px) and (max-width: 1100px)", CSS)
        self.assertIn("white-space: nowrap", CSS)
        self.assertNotIn("gamepad", NAV.lower())
        self.assertNotIn("gamepad", CSS.lower())
        self.assertNotIn("Outreterre", NAV)
        self.assertIn("overflow-wrap: normal !important", CSS)


if __name__ == "__main__":
    unittest.main()
