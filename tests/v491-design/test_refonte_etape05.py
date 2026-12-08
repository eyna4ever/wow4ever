"""Etape 05 — index d'actualités compact, sans image, SEO préservé."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FR = ROOT / "wiki/fr/actualites/index.html"
EN = ROOT / "wiki/en/news/index.html"


def _main(path: Path) -> str:
    t = path.read_text(encoding="utf-8")
    return t[t.find("<main") : t.find("</main>")]


class RefonteEtape05News(unittest.TestCase):
    def test_seo_unchanged(self):
        fr = FR.read_text(encoding="utf-8")
        self.assertIn("<title>Actualités — Wowkipedia</title>", fr)
        self.assertIn('content="Calendrier, bêta et annonces officielles."', fr)
        self.assertIn('rel="canonical" href="https://wowkipedia.com/fr/actualites/"', fr)
        self.assertIn('hreflang="en" href="https://wowkipedia.com/en/news/"', fr)
        en = EN.read_text(encoding="utf-8")
        self.assertIn("<title>News — Wowkipedia</title>", en)
        self.assertIn('content="Schedule, beta and official announcements."', en)
        self.assertIn('rel="canonical" href="https://wowkipedia.com/en/news/"', en)

    def test_lists_have_no_images(self):
        for path in (FR, EN):
            main = _main(path)
            # Étape 22 (DA) : seules les vignettes/icônes des maquettes sont admises.
            for tag in re.findall(r"<(?:img|source)\b[^>]*>", main):
                self.assertIn("assets/da-maquettes/", tag, path)
            self.assertNotIn("v2-card-img", main, path)
            self.assertIn("wk-ds-news", main)

    def test_chronological_descending_and_twenty_articles(self):
        main = _main(FR)
        section = main[main.find('id="articles"') : main.find('id="fiches"')]
        dates = []
        for art in re.finditer(r'<article class="wk-ds-news">([\s\S]*?)</article>', section):
            times = re.findall(r'<time datetime="([^"]+)">', art.group(1))
            self.assertTrue(times, "row without a publication date")
            dates.append(times[0])
        # Étape 22 : 21 articles listés (22 dossiers dont le bouchon de fusion podcast).
        listed = [p for p in (ROOT / "wiki/fr/actualites").iterdir() if p.is_dir() and p.name != "podcast-wow-forever-la-technique"]
        self.assertEqual(len(dates), len(listed))
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_existing_tabs_preserved(self):
        fr = FR.read_text(encoding="utf-8")
        self.assertIn('href="#apercu"', fr)
        self.assertIn('href="#articles"', fr)
        self.assertIn('href="#fiches"', fr)
        self.assertIn('id="articles"', fr)
        self.assertIn('id="fiches"', fr)

    def test_article_and_source_links_are_distinct(self):
        main = _main(FR)
        self.assertGreater(main.count('rel="noopener noreferrer"'), 10)
        self.assertIn("wk-ds-news-title", main)
        # a source must not be the only link on the article title
        art = re.search(r'<article class="wk-ds-news">([\s\S]*?)</article>', main).group(1)
        self.assertIn("wk-ds-news-title", art)
        self.assertIn("noopener", art)

    def test_index_links_resolve(self):
        main = _main(FR)
        missing = []
        base = FR.parent
        for href in re.findall(r'wk-ds-news-title" href="([^"]+)"', main):
            target = (base / href).resolve()
            if target.is_dir():
                ok = (target / "index.html").is_file()
            else:
                ok = target.is_file() or (Path(str(target) + "/index.html").is_file())
            if not ok:
                missing.append(href)
        self.assertEqual(missing, [])

    def test_decorative_figures_removed_from_articles_merge_untouched(self):
        art = (ROOT / "wiki/fr/actualites/sanctions-abus-blackmaw-hold/index.html").read_text(encoding="utf-8")
        main = art[art.find("<main") : art.find("</main>")]
        self.assertNotIn('class="v39-figure"', main)
        # Étape 22 (DA) : la colonne latérale DA a ses icônes ; le corps de l'article reste sans image.
        body = re.sub(r"<!-- e22-side:debut -->.*?<!-- e22-side:fin -->", "", main, flags=re.S)
        for tag in re.findall(r"<img\b[^>]*>", body):
            self.assertIn("assets/da-maquettes/", tag)
        self.assertIn('id="page-title"', art)
        self.assertIn("<title>Forever: Blizzard retire l’or et suspend des comptes après l’abus de butin au Repaire des Noiregueules", art)
        merge = (ROOT / "wiki/fr/actualites/podcast-wow-forever-la-technique/index.html").read_text(encoding="utf-8")
        self.assertIn("fusionn", merge.lower())

    def test_two_real_articles_added_merge_not_listed(self):
        fr = FR.read_text(encoding="utf-8")
        self.assertIn("guide-de-demarrage-pour-les-nouveaux-joueurs", fr)
        self.assertIn("guide-du-retour-sur-azeroth", fr)
        # merge stub must not appear as a row
        self.assertNotIn("podcast-wow-forever-la-technique/", fr[fr.find("wk-news-list") : fr.find("v39-side")])


if __name__ == "__main__":
    unittest.main()
