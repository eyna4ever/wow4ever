"""V49.1 MM07 — généralisation du gabarit pilote aux zones et catégories ciblées."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
FR_ELW = WIKI / "fr/zones/foret-d-elwynn/index.html"
EN_ELW = WIKI / "en/zones/elwynn-forest/index.html"
MULGORE = WIKI / "fr/zones/mulgore/index.html"
DUN = WIKI / "fr/zones/dun-morogh/index.html"
ORC = WIKI / "fr/races/orc-orque/index.html"
HUNTER = WIKI / "fr/classes/chasseur-chasseresse/index.html"
QUEST = WIKI / "fr/quetes/nouvelles-aventures-de-niveau-1-a-60/index.html"
NEWS = WIKI / "fr/actualites/calendrier-forever/index.html"
ATLAS = WIKI / "fr/guides/atlas-mondial/index.html"
TALENT = WIKI / "fr/guides/simulateur-de-talents/index.html"
LEVELING = WIKI / "fr/guides/generateur-de-leveling/index.html"
ENTRIES = json.loads((ROOT / "pipeline/data/entries-runtime-v43e.json").read_text(encoding="utf-8"))
ZONE_IMAGES = json.loads((ROOT / "pipeline/data/zone-images.json").read_text(encoding="utf-8"))

ZONE_SHEETS = [
    e for e in ENTRIES
    if e.get("status") == "published" and e.get("category") == "zones" and str(e.get("id", "")).startswith("forever-zone-")
]
WITHOUT_ART = [
    e for e in ZONE_SHEETS
    if e["id"] != "forever-zone-durotar" and e["id"] not in ZONE_IMAGES
]


class MM07Generalisation(unittest.TestCase):
    def test_elwynn_converted(self):
        html = FR_ELW.read_text(encoding="utf-8")
        self.assertIn("wk-pilot-panels", html)
        self.assertIn("wk-pilot-zone", html)
        self.assertIn("Données clés", html)
        self.assertNotIn("durotar-panorama", html)
        self.assertNotIn("Thrall", html)
        self.assertIn("491e07", html)

    def test_zone_with_official_image(self):
        html = MULGORE.read_text(encoding="utf-8")
        self.assertIn("wk-pilot-panels", html)
        self.assertIn("zone-jeu-mulgore", html)
        self.assertNotIn("wk-pilot-fallback", html)
        self.assertNotIn("durotar-panorama", html)

    def test_zone_without_image_uses_fallback(self):
        html = DUN.read_text(encoding="utf-8")
        self.assertIn("wk-pilot-panels", html)
        self.assertIn("wk-pilot-fallback", html)
        self.assertIn("wk-pilot-fallback-art", html)
        self.assertNotIn("Aucune illustration documentée", html)
        self.assertNotIn("No documented illustration", html)
        self.assertNotIn("<figcaption>", html.split("wk-pilot-fallback",1)[1][:400] if "wk-pilot-fallback" in html else "")
        self.assertNotIn("durotar-panorama", html)
        self.assertNotIn("art-zones-1024", html)

    def test_compact_fallback_and_crumb_alignment(self):
        css = (WIKI / "wk-design.css").read_text(encoding="utf-8")
        self.assertIn(".wk-pilot-fallback-art", css)
        self.assertIn("height:84px", css)
        self.assertNotIn("Aucune illustration documentée", css)
        self.assertIn("li:last-child", css)
        html = FR_ELW.read_text(encoding="utf-8")
        self.assertIn('aria-current="page"', html)
        self.assertIn("Forêt d'Elwynn", html)
        self.assertIn("wk-pilot-fallback", html)
        self.assertNotIn("Aucune illustration documentée", html)

    def test_class_or_race_converted(self):

        for path in (ORC, HUNTER):
            html = path.read_text(encoding="utf-8")
            self.assertIn("wk-pilot-panels", html, path)
            self.assertIn("Présentation", html)
            self.assertNotIn("Carte de Durotar", html)

    def test_quest_or_guide_converted(self):
        html = QUEST.read_text(encoding="utf-8")
        self.assertIn("wk-pilot-panels", html)
        self.assertIn("Présentation", html)

    def test_news_and_engines_untouched_layout(self):
        for path in (NEWS, ATLAS, TALENT, LEVELING):
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("wk-pilot-panels", html, path)
            self.assertNotIn("wk-pilot-zone", html, path)
            self.assertIn("491e07", html)

    def test_zones_without_illustration_list(self):
        self.assertGreaterEqual(len(WITHOUT_ART), 30)
        self.assertTrue(all(e["id"] != "forever-zone-durotar" for e in WITHOUT_ART))
        self.assertTrue(all(e["id"] not in ZONE_IMAGES for e in WITHOUT_ART))

    def test_no_invented_profession_ranges(self):
        html = FR_ELW.read_text(encoding="utf-8")
        self.assertNotRegex(html, r"compétence de métier[^.<]{0,40}1\s*[–-]\s*75")

    def test_token(self):
        hook = re.compile(r"^(?:\./|(?:\.\./)+)wk-site\.css\?v=491e37$")
        pages = list(WIKI.rglob("index.html"))
        self.assertGreaterEqual(len(pages), 6301)  # étape 22 : 6316 pages (lot 5 compris)
        for file in pages:
            text = file.read_text(encoding="utf-8")
            links = re.findall(r'<link rel="stylesheet" href="([^"]+)">', text)
            if 'http-equiv="refresh"' in text:
                continue  # redirections forum vers /community/ : pas de feuille
            self.assertTrue(any(hook.match(href) for href in links), file)
            if file.relative_to(WIKI).as_posix() != "design-system/index.html":  # vitrine du design system : pas d'en-tête
                self.assertRegex(text, r'wk-header\.js\?v=491e37')


if __name__ == "__main__":
    unittest.main()
