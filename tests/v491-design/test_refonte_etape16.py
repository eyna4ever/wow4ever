"""Étape 16 : généralisation bestiaire/loot à toutes les zones Atlas, jeton 491e30."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
MAN = json.loads((WIKI / "data" / "zones" / "bestiaire-manifest.json").read_text(encoding="utf-8"))
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
NAV = (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8")
JS = (WIKI / "wk-zone-bestiaire.js").read_text(encoding="utf-8")
ATLAS = json.loads((WIKI / "atlas-data.json").read_text(encoding="utf-8"))


class RefonteEtape16(unittest.TestCase):
    def test_token_491e30(self):
        self.assertEqual(MAN["token"], "491e30")
        self.assertRegex(JS, r"const TOKEN = '[0-9a-z]+'")  # données du bestiaire : jeton propre
        self.assertIn("import('./wk-nav-v13.js?v=491e37')", HEADER)
        self.assertIn("wk-zone-bestiaire.js?v=491e37", HEADER)
        self.assertIn("const VER = '491e37'", NAV)
        self.assertIn("wk-header.js?v=491e37", (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8"))
        self.assertIn("SEARCH_V = '491e08'", HEADER)
        self.assertIn("HEADER_V = '491e08'", HEADER)
        self.assertIn("wk-site.css?v=491e37", (WIKI / "fr/index.html").read_text(encoding="utf-8"))

    def test_all_atlas_zones_have_a_payload(self):
        atlas_ids = [z["id"] for z in ATLAS["zones"]]
        self.assertEqual(len(atlas_ids), 50)
        self.assertEqual(set(MAN["zones"]), set(atlas_ids))
        self.assertEqual(MAN["totals"]["atlasZones"], 50)
        for zid, info in MAN["zones"].items():
            path = WIKI / "data" / "zones" / info["file"]
            self.assertTrue(path.exists(), zid)
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data["token"], "491e30")
            self.assertEqual(data["zone"], zid)
            self.assertEqual(data.get("hasData"), info["hasData"])
            if info["hasData"]:
                self.assertTrue(data["npcs"] or data["objects"] or data["worldLoot"] or data["quests"])

    def test_en_slugs_resolve_in_manifest(self):
        self.assertEqual(MAN["bySlug"]["elwynn-forest"], "foret-d-elwynn")
        self.assertEqual(MAN["bySlug"]["foret-d-elwynn"], "foret-d-elwynn")
        self.assertEqual(MAN["bySlug"]["the-barrens"], "les-tarides")
        self.assertEqual(MAN["bySlug"]["orgrimmar"], "orgrimmar")
        self.assertEqual(MAN["bySlug"]["stormwind-city"], "hurlevent")
        self.assertNotIn("blackrock-mountain", MAN["bySlug"])
        self.assertNotIn("liste-des-zones", MAN["bySlug"])

    def test_no_empty_tabs_without_data_and_on_demand(self):
        self.assertIn("bestiaire-manifest.json", JS)
        self.assertIn("!info.hasData", JS or "info.hasData")
        self.assertIn("no empty tabs", JS)
        self.assertNotIn("durotar-bestiaire.json?v=", JS)
        # no giant global dump
        self.assertFalse((WIKI / "data" / "zones" / "bestiaire-all.json").exists())
        self.assertLess(MAN["totals"]["bytes"], 30 * 1024 * 1024)

    def test_no_invented_rates_across_sample(self):
        sample = ["durotar", "foret-d-elwynn", "orgrimmar", "berceau-de-l-hiver", "les-tarides", "silithus"]
        for zid in sample:
            data = json.loads((WIKI / "data" / "zones" / f"{zid}-bestiaire.json").read_text(encoding="utf-8"))
            for n in data["npcs"]:
                for row in n.get("lootObserved") or []:
                    self.assertIsNotNone(row.get("kills"))
                    if row.get("rate") is not None:
                        self.assertIsInstance(row["rate"], (int, float))
                blob = json.dumps(n.get("lootOfficial") or []) + json.dumps(n.get("lootObserved") or [])
                self.assertNotIn("originLabel", blob)
                self.assertNotIn("Classic ·", blob)
            for w in data["worldLoot"]:
                self.assertEqual(w["scope"], "world")
                if w.get("weightedObservedRate") is not None:
                    self.assertGreater(w.get("kills") or 0, 0)

    def test_unique_referential_no_parallel_pages(self):
        self.assertFalse((WIKI / "fr/zones/durotar/bestiaire/index.html").exists())
        self.assertFalse((WIKI / "fr/bestiaire-atlas/index.html").exists())
        data = json.loads((WIKI / "data" / "zones" / "foret-d-elwynn-bestiaire.json").read_text(encoding="utf-8"))
        for n in data["npcs"]:
            if n["href"]["fr"]:
                self.assertTrue(n["href"]["fr"].startswith("/fr/creatures/"))
                self.assertTrue((WIKI / n["href"]["fr"].lstrip("/").rstrip("/") / "index.html").exists())
        self.assertNotIn("gamepad", JS.lower())
        self.assertNotIn("Raveforge", JS)
        self.assertIn("Site indépendant et non officiel de Blizzard Entertainment",
                      (WIKI / "fr/zones/orgrimmar/index.html").read_text(encoding="utf-8"))

    def test_sources_credit_generalization(self):
        fr = (WIKI / "fr/sources-et-licences/index.html").read_text(encoding="utf-8")
        self.assertIn('name="robots" content="noindex,nofollow"', fr)
        self.assertIn("bestiaire-manifest.json", fr)
        self.assertIn("Drop Tables", fr)


if __name__ == "__main__":
    unittest.main()
