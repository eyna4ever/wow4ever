"""V49.1 MM08 — portail d’accueil, recherche intelligente, gabarit de fiche, carte partagée."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HOME_FR = WIKI / "fr/index.html"
HOME_EN = WIKI / "en/index.html"
HOME_ROOT = WIKI / "index.html"
ELW = WIKI / "fr/zones/foret-d-elwynn/index.html"
HYJAL = WIKI / "fr/zones/mont-hyjal/index.html"
HUNTER = WIKI / "fr/classes/chasseur-chasseresse/index.html"
HEADER = WIKI / "wk-header.js"
MAP_JS = WIKI / "wk-map.js"
CSS = WIKI / "wk-design.css"
MAP_CSS = WIKI / "wk-map.css"
INDEX = WIKI / "search-index.json"
CATALOG = WIKI / "assets/search/catalog-v49.json"


class MM08PortalSearchMap(unittest.TestCase):
    def test_home_has_portal_sections_and_cards(self):
        html = HOME_FR.read_text(encoding="utf-8")
        # Étape 22 (DA des maquettes) : le portail mm08 (data-portal / wk-portal-*) est
        # remplacé par le tableau de bord DA. Même intention : l'accueil propose les
        # rubriques outils, Atlas, fiche rapide, statistiques, actualités et guides.
        for cls in ("wk-da-tools", "wk-da-atlas", "wk-da-fiche", "wk-da-statsbar", "wk-da-newsbox", "wk-da-guidesbox"):
            self.assertIn(f'class="wk-da-panel {cls}"' if cls != "wk-da-statsbar" else f'class="{cls}"', html, cls)
        for title in ("Outils rapides", "Atlas", "Fiche rapide", "Statistiques", "Actualités & derniers articles", "Guides recommandés"):
            self.assertTrue(title in html or title.replace("&amp;", "&") in html, title)
        self.assertIn("<time datetime=", html)
        self.assertIn("Mis à jour le", html)
        self.assertIn('id="wk-home-search"', html)
        self.assertIn("491e07", html)
        self.assertNotIn("<script>alert", html)

    def test_home_root_and_en(self):
        root = HOME_ROOT.read_text(encoding="utf-8")
        en = HOME_EN.read_text(encoding="utf-8")
        self.assertIn('id="wk-home-search"', root)
        self.assertIn('class="wk-da-dash"', root)
        self.assertIn("News & latest articles", en)
        self.assertIn("Recommended guides", en)
        self.assertIn("Quick tools", en)

    def test_portal_uses_real_dates_only(self):
        html = HOME_FR.read_text(encoding="utf-8")
        for m in re.finditer(r'<time datetime="(\d{4}-\d{2}-\d{2})"', html):
            year = int(m.group(1)[:4])
            self.assertGreaterEqual(year, 2026)
            self.assertLessEqual(year, 2026)

    def test_search_combobox_and_index(self):
        overlay_src = (ROOT / "pipeline/lib/site-chrome.mjs").read_text(encoding="utf-8")
        self.assertIn('role="combobox"', overlay_src)
        self.assertIn("aria-autocomplete", overlay_src)
        js = HEADER.read_text(encoding="utf-8")
        self.assertIn("decorateResult", js)
        self.assertIn("wk-home-search", js)
        self.assertIn("aria-activedescendant", js)
        self.assertIn("ArrowDown", js)
        data = json.loads(INDEX.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["entries"]), 200)
        thumbs = [e for e in data["entries"] if e.get("thumb")]
        self.assertEqual(len(thumbs), len(data["entries"]))
        cat = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.assertEqual(cat.get("total"), 62911)

    def test_sheet_has_bilingual_name_and_glance(self):
        html = ELW.read_text(encoding="utf-8")
        self.assertIn("wk-also-name", html)
        self.assertIn("Elwynn Forest", html)
        # empty glance rows (utilisation / obtention) are hidden when unknown
        self.assertNotIn("non documenté", html)
        self.assertNotIn("not documented", html)
        self.assertIn("Sources et vérification", html)
        self.assertIn("Documenté pour WoW: Forever", html)
        self.assertIn("wk-panel-glance", html)
        # illustration, facts and map appear before the long article
        glance = html.index("wk-panel-glance")
        article = html.index('<article class="v2-article"')
        self.assertLess(glance, article)
        if 'class="wk-map"' in html:
            self.assertLess(html.index('class="wk-map"'), article)

    def test_generic_sheet_flags_missing_facts(self):
        html = HUNTER.read_text(encoding="utf-8")
        self.assertNotIn("non documenté", html)
        self.assertNotIn("not documented", html)
        self.assertIn("wk-also-name", html)

    def test_map_lazy_zoom_shapes_no_invented_pins(self):
        js = MAP_JS.read_text(encoding="utf-8")
        self.assertIn("IntersectionObserver", js)
        self.assertIn("data-shape", js)
        self.assertIn("zoom", js.lower())
        self.assertIn("Aucune coordonnée documentée", js)
        self.assertIn("svgGrid", js)
        self.assertNotIn("style=", js)  # no inline style attributes written into HTML
        css = MAP_CSS.read_text(encoding="utf-8")
        self.assertIn('data-shape="triangle"', css)
        self.assertIn('data-shape="diamond"', css)
        self.assertIn('data-shape="square"', css)
        hyjal = HYJAL.read_text(encoding="utf-8")
        self.assertIn("wk-map", hyjal)
        pins = json.loads((WIKI / "assets/carte/2482/donnees.json").read_text(encoding="utf-8")).get("pins") or []
        self.assertEqual(pins, [])

    def test_real_coordinate_coverage(self):
        maps = list((WIKI / "assets/carte").glob("*/donnees.json"))
        with_pins = 0
        pin_total = 0
        for path in maps:
            data = json.loads(path.read_text(encoding="utf-8"))
            pins = [p for p in (data.get("pins") or []) if isinstance(p.get("x"), (int, float)) and isinstance(p.get("y"), (int, float))]
            if pins:
                with_pins += 1
                pin_total += len(pins)
        # t475u pass 2: carte pins are forever-db / Polestar client coordinates (40,438)
        self.assertEqual(with_pins, 48)
        self.assertEqual(pin_total, 40438)
        self.assertEqual(len(maps), 50)

    def test_no_inline_script_on_home_or_elwynn(self):
        for path in (HOME_FR, ELW):
            html = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"<script(?![^>]*type=\"module\")[^>]*>[^<]", html), path)
            self.assertNotIn("onclick=", html)
            self.assertNotIn("<script>alert", html)

    def test_index_and_map_weights(self):
        index_bytes = INDEX.stat().st_size
        map_js = MAP_JS.stat().st_size
        self.assertLess(index_bytes, 3_000_000)
        self.assertLess(map_js, 20_000)
        self.assertGreater(index_bytes, 100_000)
        catalog = CATALOG.stat().st_size
        self.assertLess(catalog, 80_000)


if __name__ == "__main__":
    unittest.main()
