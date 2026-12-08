"""t476u–t478u pass 2: loot import, restored pins, sheets, integrity, idempotency."""
from __future__ import annotations

import json
import re
import sqlite3
import unittest
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
DB = Path("/workspace/loot-caches/forever-loot.sqlite")
INTERNAL = ROOT / "pipeline/data/internal/loot"


class Elite01Loot(unittest.TestCase):
    def test_carte_pins_restored_without_public_status(self):
        pin_total = 0
        with_pins = 0
        public_status = 0
        maps = list((WIKI / "assets/carte").iterdir())
        maps = [d for d in maps if d.is_dir() and (d / "donnees.json").is_file()]
        self.assertEqual(len(maps), 50)
        for d in maps:
            data = json.loads((d / "donnees.json").read_text(encoding="utf-8"))
            pins = data.get("pins") or []
            if pins:
                with_pins += 1
            pin_total += len(pins)
            blob = json.dumps(data)
            public_status += blob.count("a-confirmer")
        self.assertEqual(with_pins, 48)
        self.assertEqual(pin_total, 40438)
        self.assertEqual(public_status, 0)
        elw = json.loads((WIKI / "assets/carte/1429/donnees.json").read_text(encoding="utf-8"))
        self.assertEqual(len(elw.get("pins") or []), 807)

    def test_loot_store_and_rates(self):
        self.assertTrue(DB.is_file())
        c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        pairs = c.execute("select count(*) from relations").fetchone()[0]
        self.assertGreater(pairs, 10000)
        official, approx, single, averaged, empty = 0, 0, 0, 0, 0
        for (rj,) in c.execute("select rate_json from relations"):
            if not rj:
                empty += 1
                continue
            rate = json.loads(rj)
            if rate.get("kind") == "official" or rate.get("precedence") == "forever-official":
                official += 1
            elif rate.get("sourceCount", 1) > 1:
                averaged += 1
                approx += 1
            else:
                single += 1
                approx += 1
            if rate.get("display"):
                self.assertFalse(rate["display"].startswith("0") and rate.get("value") in (None, 0) and not rate.get("value"))
        report = json.loads((INTERNAL / "import-report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["pairs"], pairs)
        self.assertEqual(report["emptyRates"], empty)
        self.assertGreater(report["observedOrAverageRates"], 0)
        # unknown rates are empty, never a placeholder 0 %
        for (rj,) in c.execute("select rate_json from relations where rate_json is not null limit 500"):
            d = json.loads(rj)
            if d.get("value") is None:
                self.assertTrue(not d.get("display") or d["display"] == "")

    def test_published_sheets_not_empty_and_wired(self):
        hogger = WIKI / "fr/creatures/hogger-448/index.html"
        tara = WIKI / "fr/creatures/taragaman-the-hungerer-11520/index.html"
        item = WIKI / "fr/objets/cursed-felblade-14145/index.html"
        for p in (hogger, tara, item):
            self.assertTrue(p.is_file(), p)
            t = p.read_text(encoding="utf-8")
            self.assertIn('class="wk-loot"', t)
            self.assertIn("wk-loot.mjs?v=491e02", t)
            self.assertIn("wk-site.css?v=491e38", t)  # étape 22 : feuille unique (section 8 = tables de butin)
            self.assertIn('id="page-title"', t)
        for pth, text in ((hogger, hogger.read_text(encoding="utf-8")), (tara, tara.read_text(encoding="utf-8")), (item, item.read_text(encoding="utf-8"))):
            self.assertIn("wk-nav v39-nav", text, pth)
            self.assertIn("Encyclopédie", text, pth)
            self.assertIn("id=\"v39-side\"", text, pth)
            self.assertIn("fr/encyclopedie/", text, pth)
            self.assertIn("donnees-cles", text, pth)
            self.assertIn("v2-footer", text, pth)
            self.assertIn("wk-pilot-zone", text, pth)
        self.assertIn("data-loot-source=\"creature:448\"", hogger.read_text(encoding="utf-8"))
        self.assertIn("foret-d-elwynn", hogger.read_text(encoding="utf-8"))
        self.assertIn("wk-map", hogger.read_text(encoding="utf-8"))
        self.assertIn("gouffre-de-ragefeu", tara.read_text(encoding="utf-8"))
        self.assertIn("data-loot-item=\"14145\"", item.read_text(encoding="utf-8"))
        self.assertIn("Inhabituel", item.read_text(encoding="utf-8"))
        self.assertIn("data-q=\"2\"", item.read_text(encoding="utf-8"))
        # loot json exists and has rows
        hjson = WIKI / "assets/loot/zones/12/448.json"
        tjson = WIKI / "assets/loot/instances/ragefire/11520.json"
        ijson = WIKI / "assets/loot/items/14145.json"
        for p in (hjson, tjson, ijson):
            self.assertTrue(p.is_file(), p)
            data = json.loads(p.read_text(encoding="utf-8"))
            rows = next(iter(data.values()))
            self.assertGreater(len(rows), 0)

    def test_taragaman_pool_split(self):
        data = json.loads((WIKI / "assets/loot/instances/ragefire/11520.json").read_text(encoding="utf-8"))
        rows = data["creature:11520"]
        specific = [r for r in rows if r.get("pool") != "world"]
        world = [r for r in rows if r.get("pool") == "world"]
        self.assertEqual({r["itemId"] for r in specific}, {14145, 14148, 14149})
        self.assertGreater(len(world), 10)
        fel = next(r for r in rows if r["itemId"] == 14145)
        self.assertEqual(fel.get("rarity"), 2)

    def test_search_index_has_type_labels(self):
        idx = json.loads((WIKI / "search-index.json").read_text(encoding="utf-8"))
        by_id = {e["id"]: e for e in idx["entries"]}
        self.assertIn("forever-npc-11520", by_id)
        self.assertIn("forever-item-14145", by_id)
        e = by_id["forever-npc-11520"]
        self.assertEqual(e["status"], "published")
        self.assertTrue(e.get("typeLabel", {}).get("fr"))
        self.assertTrue(e.get("thumb"))
        self.assertTrue((WIKI / e["url"]["fr"] / "index.html").is_file())

    def test_relation_links_resolve(self):
        """No published loot JSON may point at a missing sheet."""
        missing = []
        for p in (WIKI / "assets/loot").rglob("*.json"):
            if p.name == "manifest.json":
                continue
            data = json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                continue
            for rows in data.values():
                if not isinstance(rows, list):
                    continue
                for row in rows:
                    for key in ("itemHrefFr", "itemHrefEn", "sourceHrefFr", "sourceHrefEn", "zoneHrefFr", "zoneHrefEn"):
                        href = row.get(key)
                        if not href:
                            continue
                        target = WIKI / href.lstrip("/")
                        if target.is_dir():
                            target = target / "index.html"
                        elif not target.suffix:
                            target = Path(str(target) + ("index.html" if str(target).endswith("/") else "/index.html"))
                        if not target.is_file():
                            missing.append(f"{p.name}:{key}:{href}")
                            if len(missing) >= 8:
                                self.assertEqual(missing, [], msg="\n".join(missing))
        self.assertEqual(missing, [])

    def test_internal_links_on_new_sheets(self):
        skip = re.compile(r"^(https?:|mailto:|data:|#|/account|/community|/privacy|/login)")
        missing = []
        sample = [
            WIKI / "fr/creatures/hogger-448/index.html",
            WIKI / "en/creatures/taragaman-the-hungerer-11520/index.html",
            WIKI / "fr/objets/cursed-felblade-14145/index.html",
            WIKI / "en/items/cursed-felblade-14145/index.html",
            WIKI / "fr/creatures/onyxia/index.html",
        ]
        # plus a broader sample of generated pages
        for folder in (WIKI / "fr/creatures", WIKI / "fr/objets"):
            for i, d in enumerate(sorted(p for p in folder.iterdir() if p.is_dir())):
                if i % 80 == 0:
                    sample.append(d / "index.html")
        href_re = re.compile(r"""(?:href|src)=["']([^"']+)["']""")
        for page in sample:
            if not page.is_file():
                continue
            text = page.read_text(encoding="utf-8", errors="replace")
            for href in href_re.findall(text):
                if skip.search(href) or href.startswith("data:"):
                    continue
                url = href.split("?")[0].split("#")[0]
                if not url or url in (".",):
                    continue
                target = (page.parent / url).resolve()
                try:
                    target.relative_to(WIKI.resolve())
                except ValueError:
                    continue
                if target.is_dir():
                    target = target / "index.html"
                if not target.exists():
                    missing.append(f"{page.relative_to(WIKI)} -> {href}")
                    if len(missing) >= 10:
                        break
            if len(missing) >= 10:
                break
        self.assertEqual(missing, [], msg="\n".join(missing))

    def test_import_is_idempotent(self):
        c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        pairs = c.execute("select count(*) from relations").fetchone()[0]
        dups = c.execute(
            "select count(*) from (select source_type, source_id, item_id, count(*) n from relations group by 1,2,3 having n>1)"
        ).fetchone()[0]
        self.assertEqual(dups, 0)
        report = json.loads((INTERNAL / "import-report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["pairs"], pairs)


if __name__ == "__main__":
    unittest.main()
