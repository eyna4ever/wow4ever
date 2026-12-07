"""DATA-20-APERCU : ETL déterministe, aucun taux inventé, mention « Estimation », quête 7741."""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ZONES = os.path.join(ROOT, "wiki", "data", "zones")
JS = os.path.join(ROOT, "wiki", "wk-zone-bestiaire.js")
DB = "/workspace/uploads/WOWKIPEDIA_DATA20_CORE.sqlite"
BASE = "6ab7ba600d"


def base_json(path):
    return json.loads(subprocess.check_output(["git", "-C", ROOT, "show", f"{BASE}:{path}"]))


class Data20Apercu(unittest.TestCase):
    def test_etl_replay_is_idempotent(self):
        if not os.path.exists(DB):
            self.skipTest("base DATA20 absente")
        out = subprocess.check_output(
            [sys.executable, os.path.join(ROOT, "outils", "data20", "etl_apercu.py"), "--db", DB, "--check"],
            text=True,
        )
        stats = json.loads(out)
        self.assertEqual(stats["filesChanged"], [])
        self.assertEqual(stats["ratesAdded"], 0)

    def test_existing_rates_unchanged_and_no_unlabelled_estimate(self):
        for f in sorted(glob.glob(os.path.join(ZONES, "*-bestiaire.json"))):
            rel = os.path.relpath(f, ROOT)
            before = base_json(rel)
            after = json.load(open(f, encoding="utf-8"))
            bnpc = {n["id"]: n for n in before["npcs"]}
            for n in after["npcs"]:
                b = bnpc[n["id"]]
                for key in ("lootOfficial", "lootObserved"):
                    for ra, rb in zip(n.get(key) or [], b.get(key) or []):
                        if rb.get("chance") is not None:
                            self.assertEqual(ra.get("chance"), rb.get("chance"), (rel, n["id"]))
                        if rb.get("rate") is not None:
                            self.assertEqual(ra.get("rate"), rb.get("rate"), (rel, n["id"]))
                        if ra.get("estimate") is True:
                            self.assertIsNone(rb.get("chance"))
            self.assertEqual(before["worldLoot"], after["worldLoot"], rel)
            self.assertEqual(len(before["npcs"]), len(after["npcs"]), rel)

    def test_quest_7741_fr_is_non_documente(self):
        seen = 0
        for f in sorted(glob.glob(os.path.join(ZONES, "*-bestiaire.json"))):
            for q in json.load(open(f, encoding="utf-8"))["quests"]:
                if q["id"] == 7741:
                    seen += 1
                    self.assertEqual(q["name"]["fr"], "Non documenté")
                    self.assertIsNone(q["name"]["en"])
        self.assertEqual(seen, 2)

    def test_js_labels_estimate_fr_en(self):
        js = open(JS, encoding="utf-8").read()
        self.assertIn("estimate: 'Estimation'", js)
        self.assertIn("estimate: 'Estimate'", js)
        self.assertIn("row.estimate === true", js)


if __name__ == "__main__":
    unittest.main()
