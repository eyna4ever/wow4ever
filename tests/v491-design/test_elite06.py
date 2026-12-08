"""elite-06: FR Atlas and FR zone maps show official/existing French names; EN stays English."""
from __future__ import annotations

import json
import os
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
TOKEN = "491e37"  # étape 22 : feuille unique wk-site.css et en-tête
PAGE_TOKEN = "491e38"  # étape 23 : wk-site.css, wk-header.js, wk-atlas.mjs (lots A, B, Atlas)
DATA_TOKEN = "491e07"  # données de recherche/carte (catalogue, donnees.json) : jeton propre, inchangé
HEADER = WIKI / "wk-header.js"
CATALOG_JS = WIKI / "wk-search-catalog.mjs"
ATLAS = WIKI / "wk-atlas.mjs"
MAPJS = WIKI / "wk-map.js"
SEARCH = WIKI / "assets/atlas/search-v49.json"
ATLAS_DATA = WIKI / "atlas-data.json"
COUNTS = ROOT / "pipeline/data/atlas/elite06-fr-counts.json"
EXTRACT = ROOT / "pipeline/data/atlas/official-locale-fr.json"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
NODE_PLAYWRIGHT = Path("/tmp/pw-elite04/node_modules/playwright-core")
SHOT = Path("/workspace/elite06-atlas-fr-orgrimmar-390.png")

FR_ZONE_FILTERS = ("Afficher", "Donneurs de quêtes", "Fins de quêtes", "Cibles", "Objets de quête")
EN_ZONE_FILTERS = ("Show", "Quest givers", "Quest turn-ins", "Targets", "Quest items")
FR_ATLAS_CATS = (
    "Zone / sous-zone",
    "Ville, village, camp",
    "PNJ (amical, neutre, hostile)",
    "Donneur ou objectif de quête",
    "Créature, rare, élite, boss",
)
EN_ATLAS_CATS = (
    "Zone / subzone",
    "City, village, camp",
    "NPC (friendly, neutral, hostile)",
    "Quest giver or objective",
    "Creature, rare, elite, boss",
)


class Elite06AtlasFrenchNames(unittest.TestCase):
    def test_token_current(self):
        html = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn(f"wk-header.js?v={PAGE_TOKEN}", html)
        self.assertIn(f"wk-site.css?v={PAGE_TOKEN}", html)
        self.assertNotIn("491e06", html)
        self.assertRegex(CATALOG_JS.read_text(encoding="utf-8"), r"const TOKEN = '[0-9a-z]+'")  # catalogue versionné par son propre jeton
        header = HEADER.read_text(encoding="utf-8")
        self.assertRegex(header, r"const SEARCH_V = '[0-9a-z]+'")  # index de recherche versionné par son propre jeton
        self.assertRegex(header, r"wk-search-catalog\.mjs\?v=[0-9a-z]+")
        self.assertIn(f"wk-atlas.mjs?v={PAGE_TOKEN}", header)
        atlas = ATLAS.read_text(encoding="utf-8")
        self.assertRegex(atlas, r"const VER = '[0-9a-z]+'")  # données de positions : jeton propre
        self.assertIn(f"wk-map.js?v={TOKEN}", atlas)
        self.assertNotIn("wk-map.js?v=49mm2", atlas)
        man = json.loads((WIKI / "assets/search/catalog-v49.json").read_text(encoding="utf-8"))
        self.assertEqual(man["version"], DATA_TOKEN)

    def test_wk_map_prefers_official_fr(self):
        src = MAPJS.read_text(encoding="utf-8")
        self.assertIn("function pinName(", src)
        self.assertIn("function pinNameEn(", src)
        self.assertIn("p.n_fr", src)
        self.assertIn("Never invent a translation", src)
        self.assertIn("findSheetAnchor(pinNameEn(p))", src)

    def test_fr_zone_map_filter_labels(self):
        pages = list((WIKI / "fr/zones").rglob("index.html"))
        with_map = [p for p in pages if 'class="wk-map-filters"' in p.read_text(encoding="utf-8")]
        self.assertGreaterEqual(len(with_map), 50)
        for p in with_map:
            text = p.read_text(encoding="utf-8")
            if 'class="wk-map-filters"' not in text:
                continue
            for label in FR_ZONE_FILTERS:
                self.assertIn(label, text, p)
            for label in EN_ZONE_FILTERS:
                if label == "Targets":
                    continue  # not present as English on FR
                self.assertNotIn(f">{label}<", text.replace("\n", ""), p)
            self.assertIn('data-lang="fr"', text)
            self.assertIn(f"donnees.json?v={DATA_TOKEN}", text)
            self.assertIn(f"wk-map.js?v={TOKEN}", text)

    def test_en_zone_map_filter_labels_unchanged(self):
        pages = [p for p in (WIKI / "en/zones").rglob("index.html") if 'class="wk-map-filters"' in p.read_text(encoding="utf-8")]
        self.assertGreaterEqual(len(pages), 50)
        for p in pages:
            text = p.read_text(encoding="utf-8")
            for label in EN_ZONE_FILTERS:
                self.assertIn(label, text, p)
            for label in FR_ZONE_FILTERS:
                self.assertNotIn(label, text, p)
            self.assertIn('data-lang="en"', text)

    def test_atlas_data_has_fr_categories_and_zones(self):
        data = json.loads(ATLAS_DATA.read_text(encoding="utf-8"))
        self.assertEqual(len(data["categories"]), 20)
        for c in data["categories"]:
            self.assertTrue((c["name"].get("fr") or "").strip(), c["id"])
            self.assertTrue((c["name"].get("en") or "").strip(), c["id"])
        self.assertEqual(len(data["zones"]), 50)
        for z in data["zones"]:
            self.assertTrue((z["name"].get("fr") or "").strip(), z["id"])
            self.assertTrue((z["name"].get("en") or "").strip(), z["id"])
        # distinctive official FR already present
        by = {z["id"]: z["name"] for z in data["zones"]}
        self.assertEqual(by["les-tarides"]["fr"], "Les Tarides")
        self.assertEqual(by["les-tarides"]["en"], "The Barrens")
        self.assertEqual(by["hurlevent"]["fr"], "Hurlevent")
        self.assertEqual(by["hurlevent"]["en"], "Stormwind City")

    def test_search_fr_names_are_attested_and_counted(self):
        markers = json.loads(SEARCH.read_text(encoding="utf-8"))["markers"]
        extract = json.loads(EXTRACT.read_text(encoding="utf-8"))
        official_fr = set(extract["area_map"].values()) | set(extract["go_map"].values())
        official_fr.update(v[1] for v in extract["go_id"].values() if v and v[1])
        # New fills must come from official GameObjects; pre-existing name.fr stay as they were.
        new_ids = {"object:1738", "object:1739", "object:1740"}
        with_fr = 0
        distinct = 0
        left = 0
        for m in markers:
            n = m.get("n") or {}
            fr = n.get("fr")
            en = n.get("en") or ""
            if fr:
                with_fr += 1
                if fr != en:
                    distinct += 1
                if m["id"] in new_ids:
                    self.assertIn(fr, official_fr, f"{m['id']} {fr!r} is not official")
            else:
                left += 1
                self.assertNotIn(m["id"], new_ids)
        self.assertEqual(with_fr, 75)
        self.assertEqual(distinct, 58)  # 55 already + 3 Syndicate Documents
        self.assertEqual(left, 7680)
        # new official fills
        by = {m["id"]: m["n"] for m in markers}
        for oid in ("object:1738", "object:1739", "object:1740"):
            self.assertEqual(by[oid]["en"], "Syndicate Documents")
            self.assertEqual(by[oid]["fr"], "Documents du Syndicat")
            self.assertIn(by[oid]["fr"], official_fr)
        # typography already in atlas-data was kept
        self.assertEqual(by["instance:scarlet-monastery"]["fr"], "Monastère Écarlate")
        counts = json.loads(COUNTS.read_text(encoding="utf-8"))
        self.assertEqual(counts["search"]["new_distinct_fr"], 3)
        self.assertEqual(counts["search"]["left_no_fr"], 7680)

    def test_carte_orgrimmar_pins_stay_english_without_official_fr(self):
        data = json.loads((WIKI / "assets/carte/1454/donnees.json").read_text(encoding="utf-8"))
        # No official NPC FR names — pins keep English n, no invented n_fr.
        npc = [p for p in data["pins"] if p.get("k") == "npc"]
        self.assertTrue(npc)
        self.assertTrue(any(p.get("n") == "Burning Blade Fanatic" for p in npc))
        self.assertFalse(any(p.get("n_fr") for p in npc))

    def test_carte_official_object_fr(self):
        data = json.loads((WIKI / "assets/carte/1416/donnees.json").read_text(encoding="utf-8"))
        hits = [p for p in data["pins"] if p.get("n") == "Syndicate Documents"]
        self.assertEqual(len(hits), 5)
        for p in hits:
            self.assertEqual(p.get("n_fr"), "Documents du Syndicat")

    def test_no_gameobject_id_joined_to_npc(self):
        src = (ROOT / "pipeline/scripts/update-elite06-atlas-fr.py").read_text(encoding="utf-8")
        self.assertIn("no_gameobject_id_to_npc", src)
        src_map = MAPJS.read_text(encoding="utf-8")
        self.assertIn("Never invent a translation", src_map)

    def test_fr_atlas_page_lang_and_token(self):
        text = (WIKI / "fr/guides/atlas-mondial/index.html").read_text(encoding="utf-8")
        self.assertIn('id="wk-atlas-root"', text)
        self.assertIn('data-lang="fr"', text)
        self.assertIn(f"?v={PAGE_TOKEN}", text)
        en = (WIKI / "en/guides/world-atlas/index.html").read_text(encoding="utf-8")
        self.assertIn('data-lang="en"', en)


    def test_fr_map_tiles_use_official_fr_art(self):
        fr = (WIKI / "fr/zones/orgrimmar/index.html").read_text(encoding="utf-8")
        self.assertIn("assets/carte/1454/fr/r1-c1.webp?v=491e07", fr)
        self.assertNotIn("assets/carte/1454/r1-c1.webp?v=43b", fr)
        en = (WIKI / "en/zones/orgrimmar/index.html").read_text(encoding="utf-8")
        self.assertIn("assets/carte/1454/r1-c1.webp?v=43b", en)
        self.assertNotIn("/fr/r", en)
        self.assertTrue((WIKI / "assets/carte/1454/fr/r1-c1.webp").is_file())
        self.assertTrue((WIKI / "assets/carte/1411/fr/r1-c1.webp").is_file())
        carte = WIKI / "assets/carte"
        maps = [d for d in carte.iterdir() if d.is_dir() and d.name.isdigit()]
        self.assertEqual(len(maps), 50)
        for d in maps:
            en = sorted(p.name for p in d.glob("r*-c*.webp"))
            fr = sorted(p.name for p in (d / "fr").glob("r*-c*.webp"))
            self.assertEqual(en, fr, d.name)
            self.assertTrue(en, d.name)
        # Official FR art differs from EN on tiles that carry place names.
        self.assertNotEqual(
            (WIKI / "assets/carte/1454/r1-c1.webp").read_bytes(),
            (WIKI / "assets/carte/1454/fr/r1-c1.webp").read_bytes(),
        )
        # EN and FR pages of the same zone keep the same tile grid; no invented art files.
        src = ATLAS.read_text(encoding="utf-8")
        self.assertIn("tileDir = lang === 'fr'", src)
        self.assertIn("assets/carte/${zone.map}/fr", src)

    def test_possible_area_is_transparent_green_and_data_backed(self):
        css = (WIKI / "wk-map.css").read_text(encoding="utf-8")
        self.assertIn(".wk-map-possible", css)
        self.assertIn("rgba(40,200,90,.35)", css)
        self.assertIn("rgba(16,140,55", css)  # stronger green outline
        src = ATLAS.read_text(encoding="utf-8")
        self.assertIn("function setPossibleArea", src)
        self.assertIn("setPossibleArea(true)", src)
        self.assertIn("showFocusFallback", src)
        # Only shown for a documented zone with no pin — never a guessed sub-area.
        self.assertIn("Only the official loaded zone, never a guessed sub-area", src)
        self.assertIn("possibleArea", src)
        self.assertIn("Zone possible", src)

    def test_playwright_fr_labels_en_unchanged_and_390px(self):
        if not Path(CHROME).is_file():
            self.skipTest("Google Chrome is not installed")
        if not (NODE_PLAYWRIGHT / "package.json").is_file():
            self.skipTest("playwright-core is not installed at /tmp/pw-elite04")
        script = Path(__file__).with_name("elite06_playwright.mjs")
        env = os.environ.copy()
        env["NODE_PATH"] = str(NODE_PLAYWRIGHT.parent)
        env["CHROME"] = CHROME
        env["ELITE06_SHOT"] = str(SHOT)
        proc = subprocess.run(
            ["node", str(script), str(WIKI), CHROME],
            cwd=str(script.parent),
            env=env,
            capture_output=True,
            text=True,
            timeout=240,
        )
        if proc.returncode != 0:
            self.fail(proc.stdout + "\n" + proc.stderr)
        self.assertIn("ALL ELITE06 PLAYWRIGHT CASES PASSED", proc.stdout)
        self.assertTrue(SHOT.is_file(), "missing 390px FR Orgrimmar screenshot")
        self.assertTrue(Path("/workspace/elite06-atlas-fr-durotar-390.png").is_file(), "missing 390px FR Durotar screenshot")


if __name__ == "__main__":
    unittest.main()
