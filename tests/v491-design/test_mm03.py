"""V49.1 MM03 — gabarit encyclopédie 3 colonnes (templates partagés, pas d'édition manuelle)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
FR = WIKI / "fr/zones/durotar/index.html"
EN = WIKI / "en/zones/durotar/index.html"
OMITTED = ("PNJ", "Sorts et compétences", "Factions", "NPCs", "Spells and abilities", "Factions")


def nav_labels(html):
    block = re.search(r'<ul class="wk-ency-nav">(.*?)</ul>', html, re.S)
    return re.findall(r'wk-label">(.*?)</span>', block.group(1) if block else "")


def chips(html):
    block = re.search(r'<ul class="wk-title-chips">(.*?)</ul>', html, re.S)
    return re.findall(r'wk-ds-chip">(.*?)</span>', block.group(1) if block else "")


class MM03Layout(unittest.TestCase):
    def test_durotar_fr_layout(self):
        html = FR.read_text(encoding="utf-8")
        self.assertIn('id="v39-side"', html)
        self.assertIn("Encyclopédie", html)
        self.assertIn("wk-ency-search", html)
        self.assertIn("wk-title-panel", html)
        self.assertIn('id="wk-rail"', html)
        self.assertIn("Sommaire", html)
        self.assertIn("Fiches associées", html)
        self.assertIn("rail-sources-title", html)
        self.assertIn("rail-history-title", html)
        self.assertIn("fr/guides/atlas-mondial/?z=durotar", html)
        self.assertIn('id="carte-interactive"', html)
        self.assertIn("wk-site.css?v=491e37", html)  # étape 22 : feuille unique (section 9 = cartes de zone)
        self.assertEqual(chips(html), ["Zone", "Kalimdor"])
        self.assertIn("Zones", nav_labels(html))
        self.assertIn("Guides", nav_labels(html))
        for label in OMITTED:
            self.assertNotIn(label, nav_labels(html))
        self.assertNotIn("Horde", chips(html))
        self.assertTrue(all("1-10" not in c and "1–10" not in c for c in chips(html)))

    def test_durotar_en_layout(self):
        html = EN.read_text(encoding="utf-8")
        self.assertIn("Encyclopedia", html)
        self.assertIn("Contents", html)
        self.assertIn("Related entries", html)
        self.assertIn("en/guides/world-atlas/?z=durotar", html)
        self.assertEqual(chips(html), ["Zone", "Kalimdor"])
        self.assertIn("Quests", nav_labels(html))
        for label in OMITTED:
            self.assertNotIn(label, nav_labels(html))

    def test_tokens_and_shared_template(self):
        pages = list(WIKI.rglob("index.html"))
        self.assertGreaterEqual(len(pages), 6301)  # étape 22 : 6316 pages (lot 5 compris)
        hook = re.compile(r"^(?:\./|(?:\.\./)+)wk-site\.css\?v=491e37$")
        for file in pages:
            text = file.read_text(encoding="utf-8")
            links = re.findall(r'<link rel="stylesheet" href="([^"]+)">', text)
            if 'http-equiv="refresh"' in text:
                continue  # redirections forum vers /community/ : pas de feuille
            self.assertTrue(any(hook.match(href) for href in links), file)
            if file.relative_to(WIKI).as_posix() != "design-system/index.html":  # vitrine du design system : pas d'en-tête
                self.assertRegex(text, r'wk-header\.js\?v=491e37')

    def test_css_tokens_and_cutoff_fix(self):
        css = (WIKI / "wk-design.css").read_text(encoding="utf-8")
        self.assertIn(".wk-title-panel", css)
        self.assertIn(".wk-ency-nav", css)
        self.assertIn(".wk-rail-toggle", css)
        self.assertIn("min-height:44px", css)
        self.assertNotIn("@import", css)


if __name__ == "__main__":
    unittest.main()
