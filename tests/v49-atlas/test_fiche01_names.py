"""L'Atlas reprend les titres FR du lot FICHE-01 sans changer les identifiants."""
from html import unescape
import json
from pathlib import Path
import re
import unittest

WIKI = Path(__file__).resolve().parents[2] / "wiki"
LABELS = WIKI / "assets/atlas/fiche01-noms-fr.json"


class Fiche01Names(unittest.TestCase):
    def setUp(self):
        self.labels = json.loads(LABELS.read_text(encoding="utf-8"))

    def test_examples_and_conflicts(self):
        self.assertEqual(self.labels["npc:448"], "Lardeur")
        self.assertEqual(self.labels["npc:5837"], "Bras-de-pierre")
        self.assertNotIn("npc:5832", self.labels)
        self.assertNotIn("npc:10357", self.labels)

    def test_labels_match_published_french_sheet_for_id(self):
        self.assertGreaterEqual(len(self.labels), 108)
        for key, name in self.labels.items():
            with self.subTest(key=key):
                self.assertRegex(key, r"^npc:\d+$")
                pages = list((WIKI / "fr/creatures").glob(f"*-{key.split(':')[1]}/index.html"))
                self.assertEqual(len(pages), 1)
                title = re.search(r"<h1\b[^>]*>(.*?)</h1>", pages[0].read_text(encoding="utf-8"), re.S)[1]
                self.assertEqual(unescape(title).strip(), name)
