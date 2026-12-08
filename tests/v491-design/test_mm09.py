"""V49.1 MM09 — accueil indépendant, page Encyclopédie, nav allégée, contrastes, index allégé."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
HOME_FR = WIKI / "fr/index.html"
HOME_EN = WIKI / "en/index.html"
ENCY_FR = WIKI / "fr/encyclopedie/index.html"
ENCY_EN = WIKI / "en/encyclopedia/index.html"
ELW = WIKI / "fr/zones/foret-d-elwynn/index.html"
CSS = WIKI / "wk-design.css"
HEADER = WIKI / "wk-header.js"
INDEX = WIKI / "search-index.json"
CONTRAST = Path(__file__).resolve().parent / "contrast-mm09.md"

SKIP_PREFIXES = (
    "/community/",
    "/account/",
    "/privacy/",
    "/auth/",
    "mailto:",
    "https:",
    "http:",
    "javascript:",
)


def lum(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))

    def chan(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast(fg, bg):
    a, b = lum(fg), lum(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


class HrefParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        if ad.get("id"):
            self.ids.add(ad["id"])
        if tag == "a" and "href" in ad:
            self.hrefs.append(ad["href"])


def collect_broken_links():
    broken = []
    pages = list(WIKI.rglob("index.html"))
    for page in pages:
        html = page.read_text(encoding="utf-8", errors="ignore")
        parser = HrefParser()
        parser.feed(html)
        rel = page.relative_to(WIKI)
        for href in parser.hrefs:
            raw = unquote(href.strip())
            if not raw or raw.startswith(SKIP_PREFIXES):
                continue
            if raw.startswith("#"):
                target = raw[1:]
                if target and target not in parser.ids:
                    broken.append((str(rel), href, "missing fragment"))
                continue
            parsed = urlparse(raw)
            if parsed.scheme or parsed.netloc:
                continue
            path = parsed.path
            if path.startswith(SKIP_PREFIXES):
                continue
            if path.startswith("/"):
                # site-root paths that are not wiki files
                if path.startswith(("/community/", "/account/", "/privacy/", "/auth/", "/login")):
                    continue
                candidate = (WIKI / path.lstrip("/")).resolve()
                try:
                    candidate.relative_to(WIKI.resolve())
                except ValueError:
                    broken.append((str(rel), href, "escapes wiki"))
                    continue
            else:
                candidate = (page.parent / path).resolve()
                try:
                    candidate.relative_to(WIKI.resolve())
                except ValueError:
                    continue  # outside wiki (community) already skipped
            if candidate.is_dir():
                candidate = candidate / "index.html"
            elif not candidate.suffix:
                if candidate.with_name(candidate.name + "/index.html").is_file():
                    candidate = candidate.with_name(candidate.name + "/index.html")
                elif (Path(str(candidate) + "/index.html")).is_file():
                    candidate = Path(str(candidate) + "/index.html")
            if not candidate.is_file():
                # trailing-slash directory style
                as_index = Path(str(candidate) + "/index.html") if not str(candidate).endswith("index.html") else candidate
                if not as_index.is_file():
                    broken.append((str(rel), href, "missing file"))
            if parsed.fragment:
                # only check fragments on resolved html
                dest = candidate if candidate.is_file() else Path(str(candidate) + "/index.html")
                if dest.is_file() and dest.suffix in {".html", ""}:
                    dest_ids = set(re.findall(r'\bid="([^"]+)"', dest.read_text(encoding="utf-8", errors="ignore")))
                    if parsed.fragment not in dest_ids:
                        broken.append((str(rel), href, "missing fragment on target"))
    return broken


class MM09Restructure(unittest.TestCase):
    def test_home_independent_of_encyclopedia(self):
        for path in (HOME_FR, HOME_EN, WIKI / "index.html"):
            html = path.read_text(encoding="utf-8")
            # Étape 22 : l'accueil DA (body.wk-da-home) n'a pas de colonne Encyclopédie ;
            # le bandeau DA remplace l'ancienne ligne d'accueil, le tableau de bord le portail.
            self.assertIn("wk-da-home", html)
            self.assertNotIn('id="v39-side"', html)
            self.assertNotIn("v2-hero-title", html)
            self.assertNotIn("v2-hero-kicker", html)
            self.assertIn('class="wk-da-band"', html)
            self.assertIn('id="wk-home-search"', html)
            self.assertIn('class="wk-da-dash"', html)
            self.assertIn("data-community-link", html)
            self.assertIn("491e07", html)

    def test_encyclopedia_entry_pages(self):
        fr = ENCY_FR.read_text(encoding="utf-8")
        en = ENCY_EN.read_text(encoding="utf-8")
        self.assertIn('id="v39-side"', fr)
        self.assertIn("v2-crumbs", fr)
        self.assertIn("data-wk-ency-filter", fr)
        self.assertIn("wk-ency-home", fr)
        self.assertIn("Créatures et PNJ", fr)
        self.assertIn("Mécaniques", fr)
        self.assertIn("Donjons et raids", fr)
        self.assertNotIn("data-ency-group=\"factions\"", fr)
        self.assertIn("Encyclopedia", en)
        self.assertIn("Creatures and NPCs", en)
        self.assertIn("Game mechanics", en)
        for group in ("races", "classes", "professions", "items", "quests", "zones", "creatures", "instances", "pvp", "glossary"):
            self.assertIn(f'data-ency-group="{group}"', fr)
            self.assertIn(f'data-ency-group="{group}"', en)
        # existing category URLs unchanged
        self.assertTrue((WIKI / "fr/wiki/index.html").is_file())
        self.assertTrue((WIKI / "en/wiki/index.html").is_file())
        self.assertTrue((WIKI / "fr/zones/index.html").is_file())

    def test_main_nav_is_light(self):
        for path, labels in (
            (HOME_FR, ("Accueil", "Actualités", "Encyclopédie", "Guides", "Outils")),
            (HOME_EN, ("Home", "News", "Encyclopedia", "Guides", "Tools")),
        ):
            html = path.read_text(encoding="utf-8")
            menu = re.search(r'<ul class="wk-menu">(.*)</ul>\s*<div class="wk-drawer-extra">', html, re.S).group(1)
            # five top-level items only
            tops = re.findall(r'<li class="wk-item\b', menu)
            # this counts only top-level if we strip inner lists
            top_only = re.sub(r'<div class="wk-panel"[\s\S]*?</div>', "", menu)
            self.assertEqual(len(re.findall(r'<li class="wk-item\b', top_only)), 5, path)
            for label in labels:
                self.assertIn(f">{label}</span>", top_only)
            found = re.findall(r"<span>(Accueil|Actualités|Encyclopédie|Guides|Outils|Home|News|Encyclopedia|Tools)</span>", top_only)
            self.assertEqual(tuple(found), labels)
            self.assertIn("wk-panel-ency", html)
            self.assertIn("wk-panel-tools", html)
            self.assertNotIn("wk-panel-plus", html)
            self.assertIn("atlas-mondial" if path is HOME_FR else "world-atlas", html)
        # mobile menu uses the same #wk-nav list
        self.assertIn("id=\"wk-nav\"", HOME_FR.read_text(encoding="utf-8"))
        # encyclopedia pages keep the sidebar
        self.assertIn('id="v39-side"', ELW.read_text(encoding="utf-8"))
        self.assertIn('id="v39-side"', ENCY_FR.read_text(encoding="utf-8"))

    def test_contrast_tokens_and_ratios(self):
        css = CSS.read_text(encoding="utf-8")
        self.assertIn("--wk-bg:#0D1117", css)
        self.assertIn("--wk-bg2:#161B22", css)
        self.assertIn("--wk-title:#F5F1E8", css)
        self.assertIn("--wk-text:#E2E8F0", css)
        self.assertIn("--wk-muted:#A8B3C5", css)
        self.assertIn("--wk-link:#8CB8FF", css)
        self.assertIn("--wk-gold:#D4AF67", css)
        self.assertIn("--wk-ink-on-gold:#0D1117", css)
        self.assertIn("--wk-border:#6E7681", css)
        self.assertIn("flex-wrap:nowrap", css)
        self.assertIn("overflow-x:auto", css)
        pairs = [
            ("#E2E8F0", "#0D1117", 4.5),
            ("#E2E8F0", "#161B22", 4.5),
            ("#F5F1E8", "#0D1117", 4.5),
            ("#F5F1E8", "#161B22", 4.5),
            ("#A8B3C5", "#0D1117", 4.5),
            ("#A8B3C5", "#161B22", 4.5),
            ("#8CB8FF", "#0D1117", 4.5),
            ("#8CB8FF", "#161B22", 4.5),
            ("#D4AF67", "#0D1117", 4.5),
            ("#D4AF67", "#161B22", 4.5),
            ("#0D1117", "#D4AF67", 4.5),
            ("#6E7681", "#161B22", 3.0),
            ("#6E7681", "#0D1117", 3.0),
        ]
        for fg, bg, threshold in pairs:
            ratio = contrast(fg, bg)
            self.assertGreaterEqual(ratio, threshold, f"{fg} on {bg} = {ratio:.2f} < {threshold}")
        self.assertLess(contrast("#30363D", "#161B22"), 3.0)
        self.assertTrue(CONTRAST.is_file())
        self.assertIn("15,35:1", CONTRAST.read_text(encoding="utf-8"))




    def test_mm09_tarball_includes_map_and_search_details(self):
        """These four wiki files changed after V49.1 (115810) and must be in the overlay archive."""
        import tarfile
        tar = ROOT / "deploy/v491-mm09/wow4ever-wiki-v491-mm09.tar.gz"
        with tarfile.open(tar) as archive:
            names = set(archive.getnames())
        needed = {
            "wiki/search-detail-en.json",
            "wiki/search-detail-fr.json",
            "wiki/wk-map.css",
            "wiki/wk-map.js",
        }
        self.assertTrue(needed <= names, f"missing from tarball: {sorted(needed - names)}")
        self.assertEqual(len(names), 495)

    def test_mm09_updater_uses_v491_paths(self):
        """Same layout as update-v491.sh: not /opt/wow4ever, env file existence only."""
        text = (ROOT / "deploy/v491-mm09/update-v491-mm09.sh").read_text(encoding="utf-8")
        self.assertIn("APP=$R/srv/wow4ever-app", text)
        self.assertIn("ENVF=$R/etc/wow4ever-community.env", text)
        self.assertIn('CF="${W491_CADDYFILE:-$R/etc/caddy/Caddyfile}"', text)
        self.assertIn("DB=$R/var/lib/wow4ever-community/community.sqlite3", text)
        self.assertIn("SVC=wow4ever-community.service", text)
        self.assertIn("BK=$R/root/wow4ever-backup-v491-mm09-$TS", text)
        self.assertIn("RBS=$R/root/wow4ever-rollback-v491-mm09.sh", text)
        self.assertNotIn("/opt/wow4ever", text)
        self.assertNotRegex(text, r"source\s+\"?\$ENVF|cat\s+\"?\$ENVF|\.\s+\"?\$ENVF")

    def test_drawer_containing_ancestor_has_no_backdrop_filter(self):
        """A filter on .wk-header would make the position:fixed mobile drawer clip to the header box."""
        css = re.sub(r"/\*.*?\*/", "", CSS.read_text(encoding="utf-8"), flags=re.S)
        offenders = []
        for match in re.finditer(r"([^{}@]+)\{([^{}]+)\}", css):
            selectors, body = match.group(1), match.group(2)
            filters = [part.strip() for part in body.split(";") if re.search(r"backdrop-filter", part)]
            if not filters or all(re.search(r":\s*none\b", part) for part in filters):
                continue
            for selector in selectors.split(","):
                selector = selector.strip()
                if not selector or ".wk-header" not in selector:
                    continue
                subject = re.split(r"\s+|[>+~]", selector)[-1]
                if ".wk-header" in subject and "::" not in subject:
                    offenders.append(selector)
        self.assertEqual(offenders, [], f"backdrop-filter on the drawer ancestor: {offenders}")
        self.assertRegex(css, r"\.wk-header::before\s*,\s*html\[data-theme=wow\] body\.v39 \.wk-header::before|body\.v39 \.wk-header::before")
        self.assertIn("backdrop-filter:saturate(1.1) blur(8px)", css)

    def test_search_index_slimmed(self):
        raw = INDEX.read_bytes()
        data = json.loads(raw)
        self.assertGreaterEqual(len(data["entries"]), 221)
        self.assertTrue(any(e["id"]=="forever-npc-11520" or e.get("id")=="forever-class-hunter" for e in data["entries"]))
        for item in data["entries"]:
            self.assertNotIn("sources", item)
            self.assertIn("title", item)
            self.assertIn("description", item)
            self.assertIn("thumb", item)
        self.assertLess(len(raw), 3_000_000)
        self.assertIn("data-wk-ency-filter", HEADER.read_text(encoding="utf-8"))
        self.assertIn("ui-core.mjs?v=491e07", HEADER.read_text(encoding="utf-8"))

    def test_internal_links(self):
        broken = collect_broken_links()
        self.assertEqual(broken, [], "\n".join(f"{p}: {h} ({why})" for p, h, why in broken[:40]))

    def test_fr_en_parity(self):
        for left, right in ((HOME_FR, HOME_EN), (ENCY_FR, ENCY_EN), (ELW, WIKI / "en/zones/elwynn-forest/index.html")):
            a, b = left.read_text(encoding="utf-8"), right.read_text(encoding="utf-8")
            self.assertRegex(a, r'rel="alternate" hreflang="en"')
            self.assertRegex(b, r'rel="alternate" hreflang="fr"')
            self.assertIn("wk-panel-ency", a)
            self.assertIn("wk-panel-ency", b)
            self.assertIn("wk-panel-tools", a)
            self.assertIn("wk-panel-tools", b)
        fr_entries = {p.relative_to(WIKI / "fr") for p in (WIKI / "fr").rglob("index.html")}
        en_entries = {p.relative_to(WIKI / "en") for p in (WIKI / "en").rglob("index.html")}
        # language-specific slugs differ; compare counts of leaf pages
        self.assertEqual(len(fr_entries), len(en_entries), f"FR {len(fr_entries)} vs EN {len(en_entries)}")
        self.assertIn(Path("encyclopedie/index.html"), fr_entries)
        self.assertIn(Path("encyclopedia/index.html"), en_entries)


if __name__ == "__main__":
    unittest.main()
