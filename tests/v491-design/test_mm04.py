"""V49.1 MM04 — fiche pilote Durotar (panorama original, panneaux centraux, données réelles)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
FR = WIKI / "fr/zones/durotar/index.html"
EN = WIKI / "en/zones/durotar/index.html"
ELWYNN = WIKI / "en/zones/elwynn-forest/index.html"
OTHER_ZONE = WIKI / "fr/zones/foret-d-elwynn/index.html"
FORBIDDEN = ("Thrall", "Sauranok", "Chef de guerre", "V49.1 il y a 3 j", "il y a 3 j")
PANORAMA = [
    "durotar-panorama-640.webp",
    "durotar-panorama-1024.webp",
    "durotar-panorama-1280.webp",
    "durotar-panorama-640.avif",
    "durotar-panorama-1024.avif",
    "durotar-panorama-1280.avif",
]


def ids(html):
    return re.findall(r'<section\b[^>]*\bid="([^"]+)"', html)


class MM04Pilot(unittest.TestCase):
    def test_assets_exist(self):
        for name in PANORAMA:
            path = WIKI / "assets" / name
            self.assertTrue(path.is_file(), name)
            self.assertGreater(path.stat().st_size, 1000)

    def test_durotar_fr_panels_and_panorama(self):
        html = FR.read_text(encoding="utf-8")
        self.assertIn('wk-pilot-zone', html)
        self.assertIn("wk-pilot-panels", html)
        self.assertIn("durotar-panorama-1024.webp", html)
        self.assertIn("durotar-panorama-1280.avif", html)
        self.assertIn("Illustration d’ambiance — ne constitue pas une source", html)
        self.assertIn('fetchpriority="high"', html)
        self.assertIn('id="presentation"', html)
        self.assertIn("Présentation", html)
        self.assertIn("Données clés", html)
        self.assertIn("Carte de Durotar", html)
        self.assertIn("Ouvrir dans World Atlas", html)
        self.assertIn("fr/guides/atlas-mondial/?z=durotar", html)
        self.assertIn('id="carte-interactive"', html)
        self.assertIn('class="wk-map"', html)
        self.assertIn("wk-map.js?v=491e37", html)
        # t475u: unvalidated atlas POIs are unpublished, section hidden when empty
        self.assertNotIn("à confirmer", html)
        self.assertIn("PNJ importants", html)
        self.assertIn("Quêtes de départ", html)
        self.assertIn("Liens associés", html)
        self.assertIn("Your Place in the World", html)
        self.assertIn("The New Horde", html)
        self.assertIn("Master Gadrin", html)
        self.assertIn("Innkeeper Grosk", html)
        self.assertNotIn("non indiqué", html)
        self.assertIn("Kalimdor", html)
        self.assertNotIn('id="ressources"', html)
        self.assertNotIn("Zones liées", html)
        self.assertNotRegex(html, r'<h2[^>]*>Ressources</h2>')
        for word in FORBIDDEN:
            self.assertNotIn(word, html)
        # hero is the panorama, not the generic tree
        self.assertNotIn("art-zones-1024.webp", html)
        self.assertNotIn("art-zones-640.webp", html)

    def test_durotar_en_panels(self):
        html = EN.read_text(encoding="utf-8")
        self.assertIn("wk-pilot-panels", html)
        self.assertIn("durotar-panorama-1024.webp", html)
        self.assertIn("Ambiance illustration — not a source", html)
        self.assertIn("Overview", html)
        self.assertIn("Key facts", html)
        self.assertIn("Map of Durotar", html)
        self.assertIn("Open in World Atlas", html)
        self.assertIn("en/guides/world-atlas/?z=durotar", html)
        self.assertNotIn("to be confirmed", html)
        self.assertIn("Notable NPCs", html)
        self.assertIn("Starting quests", html)
        self.assertIn("Related links", html)
        self.assertNotIn("not given", html)
        self.assertNotIn("Zones liées", html)
        self.assertNotIn("Related zones", html)
        for word in FORBIDDEN:
            self.assertNotIn(word, html)
        self.assertNotIn("art-zones-1024.webp", html)

    def test_news_and_glossary_unchanged_layout(self):
        news = WIKI / "fr/actualites/calendrier-forever/index.html"
        gloss = WIKI / "fr/glossaire/index.html" if (WIKI / "fr/glossaire/index.html").exists() else None
        pages = [p for p in (news, gloss) if p and p.exists()]
        if not pages:
            pages = [WIKI / "fr/actualites/index.html"]
        for path in pages:
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("wk-pilot-panels", html)
            self.assertNotIn("wk-pilot-zone", html)
            self.assertNotIn("durotar-panorama", html)

    def test_token(self):
        hook = re.compile(r"^(?:\./|(?:\.\./)+)wk-site\.css\?v=491e38$")
        pages = list(WIKI.rglob("index.html"))
        self.assertGreaterEqual(len(pages), 6301)  # étape 22 : 6316 pages (lot 5 compris)
        for file in pages:
            text = file.read_text(encoding="utf-8")
            links = re.findall(r'<link rel="stylesheet" href="([^"]+)">', text)
            if 'http-equiv="refresh"' in text:
                continue  # redirections forum vers /community/ : pas de feuille
            self.assertTrue(any(hook.match(href) for href in links), file)
            if file.relative_to(WIKI).as_posix() != "design-system/index.html":  # vitrine du design system : pas d'en-tête
                self.assertRegex(text, r'wk-header\.js\?v=491e38')

    def test_third_party_mark_on_unofficial_lists(self):
        html = FR.read_text(encoding="utf-8")
        for section_id in ("points-d-interet", "pnj-importants", "quetes-de-depart"):
            block = re.search(rf'<section[^>]*id="{section_id}"[\s\S]*?</section>', html)
            if section_id == "points-d-interet" and not block:
                continue  # unpublished when pins are unvalidated
            self.assertTrue(block, section_id)
            self.assertNotIn("à confirmer", block.group(0))
            self.assertNotIn("to be confirmed", block.group(0))


if __name__ == "__main__":
    unittest.main()
