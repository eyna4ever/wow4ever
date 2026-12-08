"""elite-05: search click opens the World Atlas for NPCs with a known zone."""
from __future__ import annotations

import json
import os
import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
TOKEN = "491e37"  # étape 22 : feuille unique wk-site.css et en-tête
PAGE_TOKEN = "491e38"  # étape 23 : wk-site.css, wk-header.js, wk-atlas.mjs (lots A, B, Atlas)
DATA_TOKEN = "491e07"  # données de recherche/carte (catalogue, donnees.json) : jeton propre, inchangé
HEADER = WIKI / "wk-header.js"
CATALOG = WIKI / "wk-search-catalog.mjs"
ATLAS = WIKI / "wk-atlas.mjs"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
NODE_PLAYWRIGHT = Path("/tmp/pw-elite04/node_modules/playwright-core")


def catalog_rows():
    man = json.loads((WIKI / "assets/search/catalog-v49.json").read_text(encoding="utf-8"))
    rows = []
    for key in man["chunks"]:
        data = json.loads((WIKI / man["prefix"] / f"{key}.json").read_text(encoding="utf-8"))
        rows.extend(data.get("e") or [])
    return rows, man


class Elite05AtlasSearch(unittest.TestCase):
    def test_token_current(self):
        html = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn(f"wk-header.js?v={PAGE_TOKEN}", html)
        self.assertIn(f"wk-site.css?v={PAGE_TOKEN}", html)
        self.assertNotIn("491e05", html)
        src = CATALOG.read_text(encoding="utf-8")
        self.assertRegex(src, r"const TOKEN = '[0-9a-z]+'")  # catalogue versionné par son propre jeton
        header = HEADER.read_text(encoding="utf-8")
        self.assertRegex(header, r"const SEARCH_V = '[0-9a-z]+'")  # index de recherche versionné par son propre jeton
        self.assertRegex(header, r"wk-search-catalog\.mjs\?v=[0-9a-z]+")
        self.assertIn(f"wk-atlas.mjs?v={PAGE_TOKEN}", header)
        self.assertNotIn("wk-atlas.mjs?v=49mm2", header)
        atlas = ATLAS.read_text(encoding="utf-8")
        self.assertRegex(atlas, r"const VER = '[0-9a-z]+'")  # données de positions : jeton propre
        self.assertIn(f"wk-map.js?v={TOKEN}", atlas)

    def test_q_does_not_reopen_search_on_atlas(self):
        header = HEADER.read_text(encoding="utf-8")
        self.assertIn("wk-atlas-root", header)
        self.assertIn("!onAtlas", header)
        self.assertIn("openSearch()", header)

    def test_honest_fallback_copy(self):
        src = ATLAS.read_text(encoding="utf-8")
        self.assertIn("showFocusFallback", src)
        self.assertIn("params.get('m')", src)
        self.assertIn("noPin", src)
        self.assertIn("n’est pas documentée", src)
        self.assertIn("No pin is invented", src)

    def test_nolink_label_in_header(self):
        src = HEADER.read_text(encoding="utf-8")
        self.assertIn("position non documentée", src)
        self.assertIn("undocumented position", src)
        self.assertIn("item.type === 'npc'", src)

    def test_gamon_catalog_points_at_atlas(self):
        rows = {r[0]: r for r in json.loads((WIKI / "assets/search/v49/ga.json").read_text())["e"]}
        rec = rows["npc:6466"]
        self.assertEqual(rec[6], "orgrimmar")
        href = rec[7]
        self.assertTrue(href.startswith("fr/guides/atlas-mondial/?"))
        q = parse_qs(urlparse(href).query)
        self.assertEqual(q.get("z"), ["orgrimmar"])
        self.assertEqual(q.get("m"), ["npc:6466"])
        self.assertIn("id=\"npc-6466\"", (WIKI / "fr/zones/orgrimmar/index.html").read_text(encoding="utf-8"))

    def test_npc_href_counts(self):
        rows, man = catalog_rows()
        self.assertEqual(man["version"], DATA_TOKEN)
        # Un même PNJ figure dans deux fragments si les préfixes FR et EN diffèrent.
        npc = {tuple(r) for r in rows if r[1] == "npc"}
        self.assertEqual(len(npc), 12603)
        self.assertEqual(len({r[0] for r in npc}), 12603)
        with_zone = [r for r in npc if r[6]]
        without = [r for r in npc if not r[6]]
        self.assertEqual(len(with_zone), 4698)
        self.assertEqual(len(without), 7905)
        for r in with_zone:
            href = r[7] or ""
            self.assertIn("fr/guides/atlas-mondial/?", href, r[0])
            q = parse_qs(urlparse(href).query)
            self.assertEqual(q.get("z"), [r[6]], r[0])
            self.assertEqual(unquote(q.get("m", [""])[0]), r[0], r[0])
        sheets = [r for r in without if r[7]]
        none = [r for r in without if not r[7]]
        self.assertEqual(len(sheets), 294)
        self.assertEqual(len(none), 7611)
        for r in sheets:
            self.assertNotIn("atlas-mondial", r[7])
            self.assertNotIn("world-atlas", r[7])
        # samples
        by = {r[0]: r for r in npc}
        self.assertEqual(by["npc:257861"][7], "")  # Admiral Lemora
        self.assertTrue(by["npc:5709"][7].startswith("fr/creatures/shade-of-eranikus-5709/"))

    def test_shape_does_not_invent_href_without_zone(self):
        src = CATALOG.read_text(encoding="utf-8")
        self.assertIn("function npcHref", src)
        self.assertIn("if (zid)", src)
        self.assertIn("atlas-mondial|world-atlas", src)

    def test_no_estimated_public_pins(self):
        estimated = 0
        for path in (WIKI / "assets/atlas/zones").glob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            for rec in data.get("markers") or []:
                for loc in rec.get("locations") or []:
                    if loc.get("status") == "estimated":
                        estimated += 1
                    if rec.get("status") == "estimated" and loc.get("x") is not None:
                        estimated += 1
        self.assertEqual(estimated, 0)

    def test_playwright_fr_en_desktop_mobile(self):
        if not Path(CHROME).is_file():
            self.skipTest("Google Chrome is not installed")
        if not (NODE_PLAYWRIGHT / "package.json").is_file():
            self.skipTest("playwright-core is not installed at /tmp/pw-elite04")
        script = Path(__file__).with_name("elite05_playwright.mjs")
        env = os.environ.copy()
        env["NODE_PATH"] = str(NODE_PLAYWRIGHT.parent)
        env["CHROME"] = CHROME
        env["ELITE05_SHOT"] = "/workspace/elite05-atlas-gamon-390.png"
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
        self.assertIn("ALL ELITE05 PLAYWRIGHT CASES PASSED", proc.stdout)
        self.assertTrue(Path("/workspace/elite05-atlas-gamon-390.png").is_file())


if __name__ == "__main__":
    unittest.main()
