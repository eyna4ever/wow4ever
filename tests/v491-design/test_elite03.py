"""elite-03: public indexing (sitemap, robots, canonical) and searchable catalog targets."""
from __future__ import annotations

import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
ORIGIN = "https://wowkipedia.com"
TOKEN = "491e06"
NS = {
    "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
    "xhtml": "http://www.w3.org/1999/xhtml",
}
SOURCES = {
    "fr/sources-et-licences/index.html",
    "en/sources-and-licences/index.html",
}
REDIRECTS = {
    "fr/actualites/podcast-wow-forever-la-technique/index.html",
    "en/news/wow-forever-podcast-all-about-tech/index.html",
}
STAY_NOINDEX = SOURCES | REDIRECTS


def catalog_rows():
    rows = []
    for path in (WIKI / "assets/search/v49").glob("*.json"):
        rows.extend(json.loads(path.read_text(encoding="utf-8")).get("e") or [])
    return rows


def file_for(rel: str) -> Path | None:
    path = rel.split("#", 1)[0].split("?", 1)[0].lstrip("/")
    if not path:
        cand = WIKI / "index.html"
        return cand if cand.is_file() else None
    cand = WIKI / path
    if cand.is_file():
        return cand
    if cand.is_dir() and (cand / "index.html").is_file():
        return cand / "index.html"
    alt = WIKI / (path.rstrip("/") + "/index.html")
    return alt if alt.is_file() else None


def ids_of(path: Path) -> set[str]:
    return set(re.findall(r'\bid="([^"]+)"', path.read_text(encoding="utf-8", errors="ignore")))


def target_ok(url: str, markers: set[str]) -> str | None:
    """Return an error string if the catalog URL is not a valid local target."""
    if not url:
        return "empty"
    path, frag = (url.split("#", 1) + [""])[:2]
    path, query = (path.split("?", 1) + [""])[:2]
    dest = file_for(path)
    if dest is None:
        return f"missing file {path}"
    if "guides/atlas-mondial" in path or "guides/world-atlas" in path:
        # elite-05 NPC links have z= (known zone) and m= (marker may be absent
        # from the public index: the Atlas then shows an honest card).
        # Other types may still use the elite-03 form ?q=&m= : m= must exist
        # in the Atlas index, and z= is required only when present.
        mm = re.search(r"(?:^|&)m=([^&]+)", query)
        if not mm:
            return "atlas url without m="
        mid = unquote(mm.group(1))
        zm = re.search(r"(?:^|&)z=([^&]+)", query)
        if zm:
            zid = unquote(zm.group(1))
            data = json.loads((WIKI / "atlas-data.json").read_text(encoding="utf-8"))
            known = {str(z.get("id")) for z in data.get("zones") or []} | {str(z.get("map")) for z in data.get("zones") or []}
            if zid not in known:
                return f"unknown atlas zone {zid}"
            return None
        if mid not in markers:
            return f"atlas marker missing {mid}"
        return None
    if frag and frag not in ids_of(dest):
        return f"missing id #{frag} on {path}"
    return None


class Elite03IndexingAndSearch(unittest.TestCase):
    def test_token_current(self):
        html = (WIKI / "fr/index.html").read_text(encoding="utf-8")
        self.assertIn(f"wk-design.css?v={TOKEN}", html)
        self.assertIn(f"wk-header.js?v={TOKEN}", html)
        self.assertNotIn("491e03", html)

    def test_robots_txt(self):
        text = (WIKI / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", text)
        self.assertIn("Allow: /", text)
        self.assertIn("Disallow: /community", text)
        self.assertIn("Disallow: /account", text)
        self.assertIn("Disallow: /auth/", text)
        self.assertIn("Sitemap: https://wowkipedia.com/sitemap.xml", text)

    def test_sitemap_is_valid_xml_of_public_pages(self):
        raw = (WIKI / "sitemap.xml").read_text(encoding="utf-8")
        root = ET.fromstring(raw)
        self.assertTrue(root.tag.endswith("urlset"))
        locs = []
        for url in root.findall("sm:url", NS):
            loc = url.find("sm:loc", NS)
            self.assertIsNotNone(loc)
            locs.append(loc.text)
            self.assertTrue(loc.text.startswith(ORIGIN + "/"))
            alts = {a.get("{http://www.w3.org/1999/xhtml}hreflang") or a.get("hreflang")
                    for a in url.findall("xhtml:link", NS)}
            # ElementTree uses Clark notation for attrs sometimes — also check href
            hreflangs = []
            for a in list(url):
                if a.tag.endswith("link"):
                    hreflangs.append(a.get("hreflang"))
            self.assertIn("x-default", hreflangs)
        self.assertEqual(len(locs), len(set(locs)))
        self.assertGreaterEqual(len(locs), 6000)
        self.assertNotIn(ORIGIN + "/", locs)  # apex canonicalises to /fr/
        self.assertIn(ORIGIN + "/fr/", locs)
        self.assertIn(ORIGIN + "/en/", locs)
        self.assertNotIn(ORIGIN + "/fr/sources-et-licences/", locs)
        self.assertNotIn(ORIGIN + "/en/sources-and-licences/", locs)
        missing = []
        for loc in locs:
            rel = loc[len(ORIGIN):].lstrip("/")
            if file_for(rel) is None:
                missing.append(loc)
                if len(missing) >= 8:
                    break
        self.assertEqual(missing, [], missing[:8])

    def test_public_pages_have_canonical_and_no_noindex(self):
        stay = []
        public_noindex = []
        public_no_canon = []
        for path in WIKI.rglob("index.html"):
            rel = str(path.relative_to(WIKI))
            text = path.read_text(encoding="utf-8")
            if rel in STAY_NOINDEX:
                self.assertIn('name="robots" content="noindex,nofollow"', text, rel)
                stay.append(rel)
                continue
            if 'name="robots" content="noindex' in text:
                public_noindex.append(rel)
            if 'rel="canonical" href="https://wowkipedia.com/' not in text:
                public_no_canon.append(rel)
        self.assertEqual(sorted(stay), sorted(STAY_NOINDEX))
        self.assertEqual(public_noindex, [])
        self.assertEqual(public_no_canon, [])

    def test_gamon_search_target_is_orgrimmar_atlas(self):
        rows = {r[0]: r for r in json.loads((WIKI / "assets/search/v49/ga.json").read_text())["e"]}
        rec = rows["npc:6466"]
        self.assertIn("fr/guides/atlas-mondial/?", rec[7])
        self.assertIn("z=orgrimmar", rec[7])
        self.assertIn("m=npc%3A6466", rec[7])
        page = WIKI / "fr/zones/orgrimmar/index.html"
        self.assertIn('id="npc-6466"', page.read_text(encoding="utf-8"))
        en = WIKI / "en/zones/orgrimmar/index.html"
        self.assertIn('id="npc-6466"', en.read_text(encoding="utf-8"))

    def test_felblade_search_target_is_item_sheet(self):
        # cursed felblade lives in the "cu" chunk (Cursed)
        data = json.loads((WIKI / "assets/search/v49/cu.json").read_text())
        rec = next(r for r in data["e"] if r[0] == "item:14145")
        self.assertEqual(rec[7], "fr/objets/cursed-felblade-14145/")
        self.assertTrue((WIKI / "fr/objets/cursed-felblade-14145/index.html").is_file())
        self.assertTrue((WIKI / "en/items/cursed-felblade-14145/index.html").is_file())

    def test_zero_clickable_results_without_valid_local_target(self):
        markers = {m["id"] for m in json.loads((WIKI / "assets/atlas/search-v49.json").read_text())["markers"]}
        bad = []
        empty = 0
        clickable = 0
        for row in catalog_rows():
            url = row[7] if len(row) > 7 else ""
            if not url:
                empty += 1
                continue
            clickable += 1
            err = target_ok(url, markers)
            if err:
                bad.append((row[0], row[1], url, err))
                if len(bad) >= 15:
                    break
        self.assertEqual(bad, [], bad[:8])
        self.assertGreater(clickable, 20000)
        # items without a sheet and without a zone/pin stay non-clickable
        self.assertGreater(empty, 0)

    def test_header_does_not_link_empty_targets(self):
        header = (WIKI / "wk-header.js").read_text(encoding="utf-8")
        self.assertIn("item.href ? 'a' : 'div'", header)
        self.assertIn("is-nolink", header)
        self.assertIn("wk-search-catalog.mjs?v=491e06", header)
        catalog = (WIKI / "wk-search-catalog.mjs").read_text(encoding="utf-8")
        # elite-05: a known zid may produce an Atlas href; an empty zid must not.
        self.assertIn("function npcHref", catalog)
        self.assertIn("function localizeSheet", catalog)
        self.assertIn("if (zid)", catalog)
