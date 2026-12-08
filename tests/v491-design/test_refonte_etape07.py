"""Etape 07 — fiches encyclopédiques détaillées (CSS/JS partagés, pas de réécriture fiche par fiche)."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"

# At least 3 sheets per existing type (FR + a few EN).
SAMPLES = {
    "objets": [
        "wiki/fr/objets/medallion-of-steadfast-might-17065/index.html",
        "wiki/fr/objets/nemesis-spaulders-16932/index.html",
        "wiki/fr/objets/necklace-of-purity-21678/index.html",
    ],
    "items_en": [
        "wiki/en/items/medallion-of-steadfast-might-17065/index.html",
        "wiki/en/items/nemesis-spaulders-16932/index.html",
        "wiki/en/items/necklace-of-purity-21678/index.html",
    ],
    "creatures": [
        "wiki/fr/creatures/lady-anacondra-3671/index.html",
        "wiki/fr/creatures/king-gordok-11501/index.html",
        "wiki/fr/creatures/ilifar-7734/index.html",
    ],
    "zones": [
        "wiki/fr/zones/durotar/index.html",
        "wiki/fr/zones/vallee-d-alterac/index.html",
        "wiki/en/zones/durotar/index.html",
    ],
    "quetes": [
        "wiki/fr/quetes/quetes-de-classe-demoniste/index.html",
        "wiki/fr/quetes/avantages-heritage/index.html",
        "wiki/en/quests/warlock-class-quests/index.html",
    ],
    "donjons": [
        "wiki/fr/donjons-raids/donjon-d-ombrecroc/index.html",
        "wiki/fr/donjons-raids/la-prison/index.html",
        "wiki/en/dungeons-raids/shadowfang-keep/index.html",
    ],
    "metiers": [
        "wiki/fr/metiers/recettes-forge/index.html",
        "wiki/fr/metiers/recettes-travail-du-cuir/index.html",
        "wiki/en/professions/tailoring-recipes/index.html",
    ],
    "classes": [
        "wiki/fr/classes/paladin/index.html",
        "wiki/fr/classes/chaman/index.html",
        "wiki/en/classes/hunter/index.html",
    ],
    "races": [
        "wiki/fr/races/gnome/index.html",
        "wiki/fr/races/humain-humaine/index.html",
        "wiki/en/races/orc/index.html",
    ],
    "guides": [
        "wiki/fr/guides/prise-en-charge-manette/index.html",
        "wiki/en/guides/world-atlas/index.html",
        "wiki/fr/guides/guide-debutant-jouer-a-plusieurs-groupes-donjons-campements-discord/index.html",
    ],
    "glossaire": [
        "wiki/fr/glossaire/points-d-heritage/index.html",
        "wiki/fr/glossaire/sans-royaumes-et-ensembles-de-regles/index.html",
        "wiki/en/glossary/legacy-points/index.html",
    ],
    "jcj": [
        "wiki/fr/jcj/honneur/index.html",
        "wiki/fr/jcj/saisons-jcj-et-taches-hebdomadaires/index.html",
        "wiki/en/pvp/honor/index.html",
    ],
    "articles": [
        "wiki/fr/actualites/sanctions-abus-blackmaw-hold/index.html",
        "wiki/en/news/blackmaw-hold-abuse-actions/index.html",
        "wiki/fr/actualites/correctifs-forever-5-et-6-novembre/index.html",
    ],
}


def main_of(path: Path) -> str:
    t = path.read_text(encoding="utf-8")
    a, b = t.find("<main"), t.find("</main>")
    return t[a:b] if a >= 0 and b > a else t


class RefonteEtape07Fiches(unittest.TestCase):
    def test_shared_css_and_header_injection(self):
        css = (WIKI / "wk-fiche.css").read_text(encoding="utf-8")
        self.assertIn("--wk-elite-bg", css)
        self.assertIn("#07131f", css)
        self.assertIn("#0b1c2a", css)
        self.assertIn("wk-panel-glance", css)
        self.assertIn("wk-table-wrap", css)
        self.assertIn("wk-rarity-legendary", css)
        self.assertIn("ne constitue pas une source", css)
        self.assertIn("#wk-elite-tip", css)
        js = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        self.assertIn("injectEliteFicheCss", js)
        self.assertRegex(js, r"wk-fiche\.css\?v=[0-9a-z]+")  # repli sans wk-site.css
        self.assertIn('link[href*="wk-site.css"]', js)  # étape 22 : feuille unique, portée fiche
        self.assertIn("enhanceEliteFiches", js)
        self.assertIn("data-wk-tip", js)
        # Historical tokens untouched.
        design = (WIKI / "wk-design.css").read_text(encoding="utf-8")
        self.assertRegex(design, r"--wk-bg:\s*#0[Dd]1117")

    def test_samples_exist_and_seo_intact(self):
        missing = []
        for group, rels in SAMPLES.items():
            self.assertGreaterEqual(len(rels), 3, group)
            for rel in rels:
                path = ROOT / rel
                if not path.is_file():
                    missing.append(rel)
                    continue
                html = path.read_text(encoding="utf-8")
                self.assertRegex(html, r"<title>[^<]+</title>", rel)
                self.assertIn('rel="canonical" href="https://wowkipedia.com/', html)
                self.assertIn('hreflang=', html)
                # CSS is injected, not linked on each of the 6300 sheets.
                self.assertNotIn("wk-fiche.css", html, rel)
                self.assertNotIn("wk-elite-fiche", html, rel)
        self.assertEqual(missing, [])

    def test_list_pages_untouched_by_fiche_class(self):
        for rel in (
            "wiki/fr/encyclopedie/index.html",
            "wiki/fr/objets/index.html",
            "wiki/fr/zones/index.html",
        ):
            html = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("wk-elite-ency", html, rel)
            self.assertNotIn("wk-fiche.css", html, rel)

    def test_verified_data_still_present(self):
        # Item with known iLvl / rarity / loot shard.
        item = (ROOT / "wiki/fr/objets/medallion-of-steadfast-might-17065/index.html").read_text(encoding="utf-8")
        self.assertIn("Niveau d'objet", item)
        self.assertIn(">68<", item)
        self.assertIn("Épique", item)
        self.assertIn('data-loot-file="../../../assets/loot/items/17065.json"', item)
        loot = json.loads((WIKI / "assets/loot/items/17065.json").read_text(encoding="utf-8"))
        rows = loot["17065"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["rate"]["kind"], "observed")
        self.assertEqual(rows[0]["rate"]["display"], "≈ 16.7 %")
        self.assertNotEqual(rows[0]["rate"]["value"], 0)
        # Zone map + keys preserved.
        zone = main_of(ROOT / "wiki/fr/zones/durotar/index.html")
        self.assertIn("wk-map", zone)
        self.assertIn("donnees-cles", zone)
        # Relations on a quest sheet.
        quest = main_of(ROOT / "wiki/fr/quetes/quetes-de-classe-demoniste/index.html")
        self.assertIn("wk-pilot-list", quest)
        self.assertGreater(quest.count("<a href="), 2)

    def test_sample_links_resolve(self):
        missing = []
        checked = 0
        for rels in SAMPLES.values():
            for rel in rels:
                path = ROOT / rel
                if not path.is_file():
                    continue
                main = main_of(path)
                hrefs = re.findall(r'href="(\.\./[^"#]+/)"', main)[:6]
                for href in hrefs:
                    checked += 1
                    target = (path.parent / href).resolve()
                    if not (target.is_file() or (target / "index.html").is_file()):
                        missing.append((rel, href))
        self.assertGreater(checked, 20)
        self.assertEqual(missing, [])

    def test_loot_engine_does_not_invent_zero(self):
        js = (WIKI / "wk-loot.mjs").read_text(encoding="utf-8")
        self.assertIn("no invented 0", js)
        # rate cell uses display from data, not a forced 0.
        self.assertIn("row.rate?.display", js)

    def test_functional_icons_not_stripped_from_html(self):
        rec = main_of(ROOT / "wiki/fr/metiers/recettes-forge/index.html")
        self.assertIn("icone-jeu-", rec)
        item = main_of(ROOT / "wiki/fr/objets/medallion-of-steadfast-might-17065/index.html")
        self.assertTrue("wk-sheet-ico" in item or "wk-loot-ico" in item)


if __name__ == "__main__":
    unittest.main()
