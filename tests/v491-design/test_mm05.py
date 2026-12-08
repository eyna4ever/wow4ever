"""V49.1 MM05 — relations encyclopédiques du pilote Durotar (données réelles seulement)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
FR = WIKI / "fr/zones/durotar/index.html"
EN = WIKI / "en/zones/durotar/index.html"
ELWYNN = WIKI / "fr/zones/foret-d-elwynn/index.html"


def rail_links(html):
    block = re.search(r'<nav class="v2-related v39-related"(.*?)</nav>', html, re.S)
    return re.findall(r'href="([^"]+)"', block.group(1) if block else "")


class MM05Relations(unittest.TestCase):
    def test_durotar_fr_relations(self):
        html = FR.read_text(encoding="utf-8")
        self.assertIn("wk-pilot-panels", html)
        self.assertIn("fr/creatures/bestiaire-kalimdor/#durotar", html)
        self.assertIn("fr/creatures/bestiaire-kalimdor/#r-eitrigg", html)
        self.assertIn("fr/guides/atlas-mondial/?z=durotar", html)
        self.assertIn("fr/guides/guide-debutant-histoire-des-races-horde/", html)
        self.assertIn("fr/zones/orgrimmar/", html)
        self.assertIn("Fourrure de tigre de Durotar", html)
        self.assertIn('id="objets"', html)
        self.assertIn("r-fourrure-de-tigre-de-durotar", html)
        self.assertNotIn("Zones liées", html)
        self.assertNotRegex(html, r"<h2[^>]*>Ressources</h2>")
        self.assertNotIn("Thrall", html)
        self.assertNotIn("Sauranok", html)
        rail = rail_links(html)
        self.assertTrue(any("bestiaire-kalimdor/#durotar" in h for h in rail))
        self.assertTrue(any("orgrimmar/" in h for h in rail))
        self.assertTrue(any("histoire-des-races-horde" in h for h in rail))
        self.assertFalse(any("azshara" in h for h in rail))
        # broken mat hashes rewritten
        self.assertNotRegex(html, r'href="[^"]+#mat-159"')

    def test_durotar_en_relations(self):
        html = EN.read_text(encoding="utf-8")
        self.assertIn("en/creatures/bestiary-kalimdor/#durotar", html)
        self.assertIn("en/guides/beginner-guide-race-history-horde/", html)
        self.assertIn("en/zones/orgrimmar/", html)
        self.assertIn("Durotar Tiger Fur", html)
        self.assertNotIn("Related zones", html)
        self.assertNotIn("Zones liées", html)

    def test_news_unchanged_layout(self):
        html = (WIKI / "fr/actualites/calendrier-forever/index.html").read_text(encoding="utf-8")
        self.assertNotIn("wk-pilot-panels", html)
        self.assertNotIn("durotar-panorama", html)
        self.assertNotIn("Données clés", html)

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

    def test_no_invented_profession_ranges(self):
        html = FR.read_text(encoding="utf-8")
        # no profession skill window presented as a Durotar fact
        self.assertNotRegex(html, r"<h2[^>]*>Métiers</h2>")
        self.assertNotRegex(html, r"compétence de métier[^.<]{0,40}1\s*[–-]\s*75")


if __name__ == "__main__":
    unittest.main()
