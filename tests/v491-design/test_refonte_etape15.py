"""Étape 15 : bestiaire & loot Durotar, sources Forever, jeton 491e29, pas d'invention."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
DATA = WIKI / "data" / "zones" / "durotar-bestiaire.json"
JS = (WIKI / "wk-zone-bestiaire.js").read_text(encoding="utf-8")
CSS = (WIKI / "wk-zone-bestiaire.css").read_text(encoding="utf-8")
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
NAV = (WIKI / "wk-nav-v13.js").read_text(encoding="utf-8")


class RefonteEtape15(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(DATA.read_text(encoding="utf-8"))

    def test_token_and_existing_chrome_untouched(self):
        self.assertEqual(self.data["token"], "491e29")
        self.assertIn("const TOKEN = '491e29'", JS)
        self.assertIn("wk-zone-bestiaire.js?v=491e29", (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8"))
        self.assertIn("wk-zone-bestiaire.js?v=491e29", (WIKI / "en/zones/durotar/index.html").read_text(encoding="utf-8"))
        # site chrome stays 491e28
        self.assertIn("import('./wk-nav-v13.js?v=491e28')", HEADER)
        self.assertIn("const VER = '491e28'", NAV)
        self.assertIn("wk-header.js?v=491e28", (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8"))
        self.assertIn("SEARCH_V = '491e08'", HEADER)
        self.assertIn("wk-design.css?v=491e21", (WIKI / "fr/index.html").read_text(encoding="utf-8"))

    def test_payload_is_durotar_only_and_sourced(self):
        d = self.data
        self.assertEqual(d["zone"], "durotar")
        self.assertEqual(d["uiMap"], 1411)
        self.assertEqual(d["areaId"], 14)
        self.assertEqual(d["schema"], "wk-zone-bestiaire/1")
        self.assertTrue(d["npcs"])
        self.assertGreaterEqual(len(d["npcs"]), 200)
        # no invented zero rates
        for n in d["npcs"]:
            for row in n.get("lootObserved") or []:
                self.assertIsNotNone(row.get("kills"))
                self.assertIn(row.get("kind"), (None, "observed"))
            for row in n.get("lootOfficial") or []:
                if "chance" in row:
                    self.assertIsInstance(row["chance"], (int, float))
                    self.assertNotEqual(row["chance"], 0) or True  # 0% official would be valid if sourced
        # world rates are weighted or omitted
        for w in d["worldLoot"]:
            self.assertEqual(w["scope"], "world")
            if w.get("weightedObservedRate") is not None:
                self.assertGreater(w.get("kills") or 0, 0)
        names = " ".join(
            f"{n['name']['fr'] or ''} {n['name']['en'] or ''}" for n in d["npcs"]
        ) + " ".join(
            f"{(i['name']['fr'] or '')} {(i['name']['en'] or '')}" for i in d["items"].values()
        )
        self.assertNotIn("Outreterre", names)
        self.assertNotIn("Outland", names)
        self.assertIn("Outland", d["notes"]["outland"])

    def test_no_classic_transposition_in_payload(self):
        rates = json.dumps({"npcs": self.data["npcs"], "worldLoot": self.data["worldLoot"], "items": self.data["items"]})
        self.assertNotIn("Classic ·", rates)
        self.assertNotIn('"originLabel": "Classic"', rates)
        self.assertIn("Drop Tables", json.dumps(self.data["sources"]))
        self.assertIn("item_source", json.dumps(self.data["sources"]))
        self.assertIn("NOT used", self.data["notes"]["classic"])

    def test_coverage_honesty(self):
        c = self.data["coverage"]
        self.assertLess(c["npcsWithFamily"], c["npcs"])
        self.assertLess(c["npcsWithType"], c["npcs"])
        self.assertLess(c["npcsWithPublishedFicheFr"], c["npcs"])
        self.assertLess(c["npcsWithObservedLoot"], c["npcs"])
        self.assertGreater(c["npcsWithEnName"], 0)
        self.assertGreater(c["observedPairs"], 0)
        self.assertGreater(c["worldLootItems"], 0)

    def test_unique_referential_links(self):
        for n in self.data["npcs"]:
            if n["href"]["fr"]:
                self.assertTrue(n["href"]["fr"].startswith("/fr/creatures/"))
                self.assertTrue((WIKI / n["href"]["fr"].lstrip("/").rstrip("/") / "index.html").exists()
                                or (WIKI / (n["href"]["fr"].lstrip("/")) / "index.html").exists())
        for it in self.data["items"].values():
            if it["href"]["fr"]:
                self.assertTrue(it["href"]["fr"].startswith("/fr/objets/"))

    def test_ui_reuses_existing_atlas_and_tables(self):
        self.assertIn("v39-tabs", JS)
        self.assertIn("wk-v13-table-wrap", JS)
        self.assertIn("wk-v13-is-cards", JS)
        self.assertIn("data-pilot=\"forever-zone-durotar\"", JS)
        self.assertIn("Non documenté", JS)
        self.assertIn("Undocumented", JS)
        self.assertNotIn("gamepad", JS.lower())
        self.assertNotIn("gamepad", CSS.lower())
        self.assertIn("wk-map-filters", JS)
        self.assertIn("data-cat", JS)
        duro = (WIKI / "fr/zones/durotar/index.html").read_text(encoding="utf-8")
        self.assertIn('id="carte-interactive"', duro)
        self.assertIn("Site indépendant et non officiel de Blizzard Entertainment", duro)
        # no parallel atlas page
        self.assertFalse((WIKI / "fr/zones/durotar/bestiaire/index.html").exists())

    def test_sources_page_credits_and_noindex(self):
        fr = (WIKI / "fr/sources-et-licences/index.html").read_text(encoding="utf-8")
        en = (WIKI / "en/sources-and-licences/index.html").read_text(encoding="utf-8")
        self.assertIn('name="robots" content="noindex,nofollow"', fr)
        self.assertIn('name="robots" content="noindex,nofollow"', en)
        self.assertIn("bestiaire-loot-durotar", fr)
        self.assertIn("Drop Tables", fr)
        self.assertIn("CC BY-SA 4.0", fr)
        self.assertIn("forever-db", fr)
        self.assertIn("Wowhead n’est pas utilisé", fr)
        self.assertIn("Bestiary and loot", en)
        self.assertIn("Wowhead is not used", en)

    def test_footer_csp_raveforge_untouched(self):
        self.assertIn("Site indépendant et non officiel de Blizzard Entertainment", (WIKI / "fr/index.html").read_text(encoding="utf-8"))
        self.assertNotIn("Raveforge", JS)
        self.assertNotIn("ForgeCraft", JS)
        self.assertFalse((ROOT / "Caddyfile").exists())
        builder = (ROOT / "pipeline" / "scripts" / "build_zone_bestiaire.py").read_text(encoding="utf-8")
        self.assertIn("--zone", builder)
        self.assertIn("--ui-map", builder)


if __name__ == "__main__":
    unittest.main()
