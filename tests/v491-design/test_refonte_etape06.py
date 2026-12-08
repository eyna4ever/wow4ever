"""Etape 06 — encyclopédie / listes / recherche, sans toucher aux fiches."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"

LISTS = [
    "wiki/fr/encyclopedie/index.html",
    "wiki/en/encyclopedia/index.html",
    "wiki/fr/le-jeu/index.html",
    "wiki/en/the-game/index.html",
    "wiki/fr/zones/index.html",
    "wiki/en/zones/index.html",
    "wiki/fr/objets/index.html",
    "wiki/en/items/index.html",
    "wiki/fr/classes/index.html",
    "wiki/fr/wiki/index.html",
    "wiki/fr/zones/liste-des-zones/index.html",
    "wiki/en/zones/zone-list/index.html",
    "wiki/fr/quetes/index.html",
    "wiki/fr/guides/index.html",
]


def main_of(path: Path) -> str:
    t = path.read_text(encoding="utf-8")
    return t[t.find("<main") : t.find("</main>")]


class RefonteEtape06Ency(unittest.TestCase):
    def test_list_pages_have_elite_css_and_class(self):
        for rel in LISTS:
            html = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("wk-site.css?v=491e37", html, rel)  # étape 22 : feuille unique (section 17 = index encyclopédie)
            self.assertIn("wk-elite-ency", html, rel)
            self.assertIn('rel="canonical"', html)

    def test_seo_titles_unchanged_sample(self):
        expected = {
            "wiki/fr/encyclopedie/index.html": "Encyclopédie — Wowkipedia",
            "wiki/fr/zones/index.html": "Zones — Wowkipedia",
            "wiki/fr/objets/index.html": "Objets — Wowkipedia",
            "wiki/fr/le-jeu/index.html": "Le jeu — Wowkipedia",
            "wiki/en/encyclopedia/index.html": None,  # filled below
        }
        en = (ROOT / "wiki/en/encyclopedia/index.html").read_text(encoding="utf-8")
        title = re.search(r"<title>([^<]+)", en).group(1)
        self.assertTrue(title.endswith("Wowkipedia"))
        for rel, title in expected.items():
            if title is None:
                continue
            html = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(f"<title>{title}</title>", html)
            self.assertIn('rel="canonical" href="https://wowkipedia.com/', html)

    def test_no_decorative_images_in_list_mains(self):
        for rel in LISTS:
            main = main_of(ROOT / rel)
            # Étape 22 (DA) : seules les icônes/vignettes des maquettes sont admises.
            for tag in re.findall(r"<(?:img|source)\b[^>]*>", main):
                self.assertIn("assets/da-maquettes/", tag, rel)
            self.assertNotIn("v2-card-img", main, rel)
            self.assertNotIn("v2-lead-img", main, rel)
            self.assertNotRegex(main, r"ne constitue pas une source", rel)

    def test_tables_are_wrapped_when_present(self):
        for rel in (
            "wiki/fr/zones/index.html",
            "wiki/fr/objets/index.html",
            "wiki/fr/zones/liste-des-zones/index.html",
        ):
            main = main_of(ROOT / rel)
            self.assertIn("wk-table-wrap", main, rel)
            self.assertIn("<table", main, rel)
            self.assertGreater(main.count("<a href="), 3, rel)

    def test_fr_rail_toggle_label(self):
        for rel in ("wiki/fr/zones/index.html", "wiki/fr/objets/index.html", "wiki/fr/le-jeu/index.html"):
            html = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("</svg><span>Encyclopédie</span></button>", html, rel)

    def test_filters_present(self):
        for rel in LISTS:
            html = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("data-wk-ency-filter", html, rel)
            self.assertIn('id="wk-ency-filter"', html, rel)
            main = html.find("<main")
            filt = html.find('id="wk-ency-filter-form"')
            self.assertGreater(filt, main, rel)

    def test_filter_is_inside_main_on_all_elite_lists(self):
        bad = []
        for path in (ROOT / "wiki").rglob("index.html"):
            html = path.read_text(encoding="utf-8")
            if "wk-elite-ency" not in html:
                continue
            if 'id="wk-ency-filter-form"' not in html:
                continue
            if html.find('id="wk-ency-filter-form"') < html.find("<main"):
                bad.append(str(path.relative_to(ROOT)))
        self.assertEqual(bad, [])

    def test_sample_links_resolve(self):
        missing = []
        for rel in (
            "wiki/fr/zones/index.html",
            "wiki/fr/objets/index.html",
            "wiki/fr/encyclopedie/index.html",
            "wiki/fr/classes/index.html",
            "wiki/fr/le-jeu/index.html",
            "wiki/en/zones/index.html",
        ):
            path = ROOT / rel
            main = main_of(path)
            hrefs = re.findall(r'<a href="(\.\./[^"]+/)"', main)[:8]
            self.assertTrue(hrefs, rel)
            for href in hrefs:
                target = (path.parent / href).resolve()
                ok = target.is_file() or (target / "index.html").is_file()
                if not ok:
                    missing.append((rel, href))
        self.assertEqual(missing, [])

    def test_detail_sheets_not_rewritten(self):
        # A representative fiche must not get the list-page class or ency CSS link.
        for rel in (
            "wiki/fr/zones/durotar/index.html",
            "wiki/en/zones/durotar/index.html",
            "wiki/fr/actualites/sanctions-abus-blackmaw-hold/index.html",
        ):
            path = ROOT / rel
            if not path.is_file():
                continue
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("wk-elite-ency", html, rel)
            self.assertNotIn("wk-ency.css", html, rel)

    def test_shared_css_exists_and_keeps_historical_tokens(self):
        css = (WIKI / "wk-ency.css").read_text(encoding="utf-8")
        self.assertIn("--wk-elite-bg", css)
        self.assertIn("#07131f", css)
        self.assertIn("wk-table-wrap", css)
        design = (WIKI / "wk-design.css").read_text(encoding="utf-8")
        self.assertIn("wk-rarity-legendary", design)  # étape 11 : raretés déplacées, globaux
        self.assertIn("wk-table-wrap", design)
        self.assertRegex(design, r"--wk-bg:\s*#0[Dd]1117")

    def test_header_skips_result_thumbs(self):
        js = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        self.assertIn("injectEliteEncyCss", js)
        self.assertIn("wk-result-ico", js)
        self.assertNotIn("wk-result-thumb", js)
        self.assertIn("item.utility", js)


if __name__ == "__main__":
    unittest.main()
