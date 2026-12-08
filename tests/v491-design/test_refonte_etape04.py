"""Etape 04 — dashboard accueil: SEO preserve, compteurs reels, pas de fiction, routes."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
JSON = WIKI / "assets/dashboard/dashboard-491e09.json"
HOMES = [WIKI / "fr/index.html", WIKI / "en/index.html", WIKI / "index.html"]


class RefonteEtape04Dashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p: p.read_text(encoding="utf-8") for p in HOMES}
        cls.data = json.loads(JSON.read_text(encoding="utf-8"))

    def test_seo_tags_unchanged_from_committed_head_values(self):
        fr = self.pages[WIKI / "fr/index.html"]
        self.assertIn("<title>Le wiki communautaire de World of Warcraft: Forever — Wowkipedia</title>", fr)
        self.assertIn('content="Wiki communautaire indépendant de World of Warcraft: Forever."', fr)
        self.assertIn('rel="canonical" href="https://wowkipedia.com/fr/"', fr)
        self.assertIn('hreflang="en" href="https://wowkipedia.com/en/"', fr)
        self.assertIn('hreflang="fr" href="https://wowkipedia.com/fr/"', fr)
        en = self.pages[WIKI / "en/index.html"]
        self.assertIn("<title>The World of Warcraft: Forever community wiki — Wowkipedia</title>", en)
        self.assertIn('content="Independent community wiki for World of Warcraft: Forever."', en)
        self.assertIn('rel="canonical" href="https://wowkipedia.com/en/"', en)

    def test_search_mount_and_header_scripts(self):
        for p, html in self.pages.items():
            self.assertIn('id="wk-home-search"', html, p)
            self.assertIn("data-wk-search-mount", html, p)
            self.assertIn('id="hero-title"', html, p)
            self.assertIn("wk-site.css?v=491e37", html, p)  # étape 22 : feuille unique (section 15 = accueil)
            self.assertIn("wk-dashboard.js?v=491e37", html, p)
            self.assertIn("wk-density.js?v=491e10", html, p)
            self.assertIn("wk-header.js?v=491e37", html, p)
            self.assertIn("wk-site.css?v=491e37", html, p)

    def test_uses_ds_box_not_wk_panel_in_main(self):
        for p, html in self.pages.items():
            main = html[html.find("<main") : html.find("</main>")]
            self.assertIn("wk-ds-box", main, p)
            self.assertIn("wk-ds-dashboard", main, p)
            self.assertNotIn("wk-panel", main, p)
            self.assertNotIn("wk-portal-thumb", main, p)

    def test_no_fictional_counters_or_fake_profile(self):
        forbidden = ["142856", "142 856", "142,856", "Jean-Luc", "Niveau 60"]
        for p, html in self.pages.items():
            for token in forbidden:
                self.assertNotIn(token, html, f"{p} contains {token}")

    def test_published_counts_match_folders_and_catalog(self):
        data = self.data
        self.assertEqual(data["catalog_total"], 62911)
        self.assertEqual(data["published"]["fr"]["zones"], 54)
        self.assertEqual(data["published"]["fr"]["creatures"], 1032)
        self.assertEqual(data["published"]["fr"]["actualites"], 21)
        self.assertEqual(data["published"]["fr"]["guides"], 19)
        self.assertEqual(data["published"]["fr"]["metiers"], 28)
        self.assertEqual(data["catalog_counts"]["item"], 26274)
        self.assertEqual(data["catalog_counts"]["npc"], 12603)
        self.assertEqual(data["catalog_counts"]["recipe"], 4011)
        fr = self.pages[WIKI / "fr/index.html"]
        # professions must not be mapped to 4011 recipes
        metiers = re.search(r"M[ée]tiers</span><span class=\"wk-ds-tile-counts\">(.*?)</span></a>", fr)
        self.assertIsNotNone(metiers)
        self.assertNotIn("4", metiers.group(1)[metiers.group(1).find("28"): metiers.group(1).find("28")+10] if "28" in metiers.group(1) else "fail")
        self.assertIn("28", metiers.group(1))
        self.assertNotIn("4\u00a0011", metiers.group(1))
        self.assertNotIn("4011", metiers.group(1))
        self.assertIn("Fiches publi", fr)
        self.assertIn("Catalogue de recherche", fr)
        self.assertIn("1\u00a0032", fr)
        self.assertIn("2\u00a0668", fr)
        self.assertIn("12\u00a0603", fr)

    def test_events_and_service_status_are_absent(self):
        for p, html in self.pages.items():
            main = html[html.find("<main") : html.find("</main>")]
            self.assertNotRegex(main, r"\u00c9tat (de WoW|des services)")
            self.assertNotIn("service status", main.lower())
            self.assertNotIn("prochains \u00e9v\u00e9nements", main.lower())
            # no events widget
            self.assertNotIn('data-wk-widget="events"', main)

    def test_anonymous_account_uses_existing_login(self):
        fr = self.pages[WIKI / "fr/index.html"]
        self.assertIn('href="/account/"', fr)
        self.assertIn("Visiteur anonyme", fr)
        self.assertNotIn("data-wk-widget=\"events\"", fr)

    def test_news_rows_have_no_images_and_have_sources(self):
        fr = self.pages[WIKI / "fr/index.html"]
        news = fr[fr.find("portal-news-title") : fr.find("tools-title")]
        self.assertNotIn("<img", news)
        self.assertIn("wk-ds-news", news)
        self.assertIn("https://us.forums.blizzard.com", news)
        self.assertIn("rel=\"noopener noreferrer\"", news)

    def test_main_wiki_links_resolve_in_tree(self):
        fr = self.pages[WIKI / "fr/index.html"]
        main = fr[fr.find("<main") : fr.find("</main>")]
        hrefs = re.findall(r'href="([^"]+)"', main)
        missing = []
        skip_prefix = ("http://", "https://", "/community/", "/account/", "/privacy/", "mailto:")
        for href in hrefs:
            if href.startswith(skip_prefix) or href.startswith("#"):
                continue
            # resolve relative to wiki/fr/index.html
            target = (WIKI / "fr" / href).resolve()
            if not str(target).startswith(str(WIKI.resolve())):
                missing.append(("outside", href))
                continue
            if target.is_dir():
                ok = (target / "index.html").is_file()
            else:
                ok = target.is_file() or (Path(str(target) + "/index.html").is_file())
            if not ok:
                missing.append(href)
        self.assertEqual(missing, [], f"dead wiki links: {missing}")

    def test_widget_registry_present(self):
        fr = self.pages[WIKI / "fr/index.html"]
        for wid in ("categories", "community", "news", "tools", "updates", "account", "guides", "quicklinks", "customize"):
            self.assertIn(f'data-wk-widget="{wid}"', fr)
        js = (WIKI / "wk-dashboard.js").read_text(encoding="utf-8")
        self.assertIn("wk-dashboard-widgets", js)

    def test_csp_and_design_tokens_untouched(self):
        css = (WIKI / "wk-design.css").read_text(encoding="utf-8")
        # etape 04 did not append to wk-design.css
        self.assertNotIn("Elite-04", css)
        self.assertNotIn("wk-dashboard", css)


if __name__ == "__main__":
    unittest.main()
