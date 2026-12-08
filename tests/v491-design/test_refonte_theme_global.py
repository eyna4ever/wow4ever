"""Thème Forever élite appliqué à toutes les pages via composants partagés."""
from __future__ import annotations

import re
import unittest
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HEADER = (WIKI / "wk-header.js").read_text(encoding="utf-8")
SHELL = (WIKI / "wk-elite-shell.js").read_text(encoding="utf-8")
THEME = (WIKI / "wk-theme-global.css").read_text(encoding="utf-8")
ATLAS = (WIKI / "wk-atlas.mjs").read_text(encoding="utf-8")
APP = (ROOT / "community" / "app.py").read_text(encoding="utf-8")
BASE = (ROOT / "community" / "templates" / "base.html").read_text(encoding="utf-8")

SKIP_PREFIX = (
    "mailto:", "javascript:", "http://", "https://", "data:",
)
COMMUNITY_PREFIX = ("/community", "/privacy", "/account", "/notifications", "/moderation", "/login", "/logout")

def kind(rel: str) -> str:
    rel = rel.replace("\\", "/")
    if rel in ("index.html", "fr/index.html", "en/index.html"):
        return "accueil"
    mapping = [
        ("fr/actualites/", "en/news/", "actualites"),
        ("fr/encyclopedie/", "en/encyclopedia/", "encyclopedie"),
        ("fr/wiki/", "en/wiki/", "wiki-az"),
        ("fr/le-jeu/", "en/the-game/", "le-jeu"),
        ("fr/zones/", "en/zones/", "zones"),
        ("fr/donjons-raids/", "en/dungeons-raids/", "donjons"),
        ("fr/creatures/", "en/creatures/", "creatures"),
        ("fr/metiers/", "en/professions/", "metiers"),
        ("fr/objets/", "en/items/", "objets"),
        ("fr/quetes/", "en/quests/", "quetes"),
        ("fr/jcj/", "en/pvp/", "jcj"),
        ("fr/classes/", "en/classes/", "classes"),
        ("fr/races/", "en/races/", "races"),
        ("fr/guides/atlas-mondial", "en/guides/world-atlas", "atlas"),
        ("fr/guides/generateur-de-leveling", "en/guides/leveling-builder", "outil-leveling"),
        ("fr/guides/simulateur-de-talents", "en/guides/talent-builder", "outil-talents"),
        ("fr/guides/", "en/guides/", "guides"),
        ("fr/glossaire/", "en/glossary/", "glossaire"),
        ("fr/sources-et-licences/", "en/sources-and-licences/", "sources"),
    ]
    for a, b, k in mapping:
        if rel.startswith(a) or rel.startswith(b):
            return k
    if rel == "design-system/index.html":
        return "design-system"
    return "autre"


class ThemeGlobal(unittest.TestCase):
    def test_shared_loader_and_tokens(self):
        self.assertIn("wk-elite-shell.js?v=491e21", HEADER)
        self.assertIn("wk-theme-global.css?v=491e19", SHELL)
        self.assertIn("--wk-elite-bg", THEME)
        self.assertIn("overflow-wrap:anywhere", THEME.replace(" ", ""))
        self.assertIn("document.body?.classList.contains('community'))", HEADER)
        # catalog / atlas data tokens unchanged
        self.assertIn("const SEARCH_V = '491e08'", HEADER)
        self.assertIn("const VER = '491e16'", ATLAS)
        self.assertIn("wk-map.js?v=491e37", ATLAS)
        self.assertIn("positions-forever-491e16", ATLAS)
        self.assertLess(len(THEME.encode()), 2048)

    def test_wiki_pages_have_versioned_header(self):
        missing = []
        for p in WIKI.rglob("*.html"):
            rel = str(p.relative_to(WIKI)).replace("\\", "/")
            t = p.read_text(encoding="utf-8")
            if rel == "design-system/index.html":
                self.assertIn("wk-ds-shell", t)
                continue
            # Forum redirect pages (étape 14) have no chrome by design.
            if rel in ("fr/forum/index.html", "en/forum/index.html"):
                self.assertIn("noindex", t)
                continue
            if "wk-header.js?v=491e37" not in t:
                missing.append(rel)
        self.assertEqual(missing, [])

    def test_community_base_and_allowlist(self):
        self.assertIn("wk-header.js?v=491e37", BASE)
        self.assertIn('class="v2-wrap community-main wk-ds-shell"', BASE)
        self.assertIn("wk-density.js?v=491e10", BASE)
        for name in ("wk-elite-shell.js", "wk-theme-global.css", "wk-density.js"):
            self.assertIn(f"'{name}'", APP)

    def test_no_custom_404_invented(self):
        pages = list(WIKI.rglob("404.html")) + list(WIKI.rglob("**/page-404/**"))
        self.assertEqual(pages, [])

    def test_sample_internal_links_resolve(self):
        samples = [
            "fr/index.html", "en/index.html",
            "fr/actualites/index.html", "en/news/index.html",
            "fr/encyclopedie/index.html", "en/encyclopedia/index.html",
            "fr/wiki/index.html",
            "fr/zones/index.html", "fr/zones/durotar/index.html", "en/zones/durotar/index.html",
            "fr/donjons-raids/index.html", "fr/donjons-raids/donjon-d-ombrecroc/index.html",
            "fr/creatures/index.html", "fr/creatures/hogger-448/index.html", "en/creatures/hogger-448/index.html",
            "fr/metiers/index.html", "fr/metiers/recettes-forge/index.html",
            "fr/objets/index.html", "fr/objets/worn-shortsword-25/index.html",
            "fr/quetes/index.html", "fr/jcj/index.html",
            "fr/classes/paladin/index.html", "fr/races/orc-orque/index.html",
            "fr/guides/index.html", "fr/guides/installer-le-jeu-et-recuperer-son-compte/index.html",
            "fr/guides/atlas-mondial/index.html",
            "fr/sources-et-licences/index.html", "en/sources-and-licences/index.html",
            "fr/le-jeu/index.html", "fr/glossaire/index.html",
        ]
        dead = []
        checked = 0
        for rel in samples:
            page = WIKI / rel
            self.assertTrue(page.is_file(), rel)
            text = page.read_text(encoding="utf-8")
            for href in re.findall(r'href="([^"]+)"', text):
                if href.startswith(("#",)) or href.startswith(SKIP_PREFIX):
                    continue
                if href.startswith(COMMUNITY_PREFIX) or href.startswith("/discord"):
                    continue
                path = urlparse(href).path
                if not path or path == "/":
                    continue
                checked += 1
                if path.startswith("/"):
                    target = WIKI / unquote(path).lstrip("/")
                else:
                    target = (page.parent / unquote(path)).resolve()
                    try:
                        target.relative_to(WIKI.resolve())
                    except ValueError:
                        continue
                if target.is_dir():
                    target = target / "index.html"
                if target.suffix not in {".html", ".css", ".js", ".mjs", ".json", ".svg", ".png", ".webp", ".woff2", ".txt", ".xml"}:
                    if not target.suffix:
                        target = target / "index.html"
                if not target.exists():
                    dead.append(f"{rel} -> {href}")
        self.assertEqual(dead, [], msg=f"checked={checked}")
        self.assertGreater(checked, 80)

    def test_coverage_kinds_exist_fr_and_en(self):
        counts = defaultdict(lambda: {"fr": 0, "en": 0, "other": 0})
        for p in WIKI.rglob("*.html"):
            rel = str(p.relative_to(WIKI)).replace("\\", "/")
            k = kind(rel)
            loc = "fr" if rel.startswith("fr/") or rel == "index.html" else "en" if rel.startswith("en/") else "other"
            counts[k][loc] += 1
        for needed in (
            "accueil", "actualites", "encyclopedie", "wiki-az", "le-jeu", "zones",
            "donjons", "creatures", "metiers", "objets", "quetes", "jcj",
            "classes", "races", "guides", "atlas", "outil-leveling", "outil-talents",
            "glossaire", "sources",
        ):
            self.assertGreater(counts[needed]["fr"], 0, needed)
            self.assertGreater(counts[needed]["en"], 0, needed)


if __name__ == "__main__":
    unittest.main()
