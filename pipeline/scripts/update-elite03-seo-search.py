#!/usr/bin/env python3
"""V49.1 elite-03: open public pages to indexing + give every search hit a real target.

- sitemap.xml + robots.txt, remove noindex on public pages, canonical + hreflang
- Fill catalog URL (field 7) with: existing sheet, else zone page#anchor (added if needed),
  else atlas pin; leave empty when no local target exists.
Does not invent facts, regenerate images, or touch Caddy / Raveforge.
"""
from __future__ import annotations

import hashlib, html, json, re, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlencode,  quote, urljoin

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
ORIGIN = "https://wowkipedia.com"
TOKEN_OLD, TOKEN_NEW = "491e05", "491e06"
CATALOG_VER = "491e06"
LASTMOD = date(2026, 11, 30).isoformat()
CHUNK_DIR = WIKI / "assets/search/v49"
MANIFEST = WIKI / "assets/search/catalog-v49.json"

FOLD_MAP = str.maketrans({
    "œ": "oe", "Œ": "oe", "æ": "ae", "Æ": "ae", "ß": "ss",
    "ø": "o", "Ø": "o", "ł": "l", "Ł": "l", "đ": "d",
})

SOURCES = {
    "fr/sources-et-licences/index.html",
    "en/sources-and-licences/index.html",
}
NPC_TYPES = {"npc", "vendor", "trainer", "service", "transport", "pet", "creature"}
OBJECT_TYPES = {"object", "poi", "treasure", "ore", "herb"}
QUEST_TYPES = {"quest"}

TYPE_LABELS = {
    "npc": ("PNJ", "NPCs"),
    "vendor": ("Vendeurs", "Vendors"),
    "trainer": ("Maîtres", "Trainers"),
    "service": ("Services", "Services"),
    "transport": ("Transport", "Transport"),
    "pet": ("Mascottes", "Pets"),
    "creature": ("Créatures", "Creatures"),
    "quest": ("Quêtes", "Quests"),
    "object": ("Objets du décor", "World objects"),
    "poi": ("Points d’intérêt", "Points of interest"),
    "treasure": ("Trésors", "Treasures"),
    "ore": ("Gisements", "Ore nodes"),
    "herb": ("Plantes", "Herb nodes"),
}


def fold(value: str) -> str:
    if not value:
        return ""
    s = unicodedata.normalize("NFD", html.unescape(value).lower().translate(FOLD_MAP))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^\w+%]+", " ", s, flags=re.UNICODE)
    return re.sub(r"\s+", " ", s).strip()


def loc_of(rel: str) -> str:
    if rel in {"index.html", ""}:
        return ORIGIN + "/"
    return ORIGIN + "/" + rel[: -len("index.html")] if rel.endswith("index.html") else ORIGIN + "/" + rel


def file_for(rel_url: str) -> Path | None:
    """Map a site-relative URL (no origin, optional # or ?) to a wiki file."""
    path = rel_url.split("#", 1)[0].split("?", 1)[0]
    path = path.lstrip("/")
    if not path:
        return WIKI / "index.html"
    cand = WIKI / path
    if cand.is_file():
        return cand
    if cand.is_dir() and (cand / "index.html").is_file():
        return cand / "index.html"
    if not cand.suffix and (WIKI / (path.rstrip("/") + "/index.html")).is_file():
        return WIKI / (path.rstrip("/") + "/index.html")
    return None


def load_catalog_rows():
    chunks = {}
    rows = []
    for path in sorted(CHUNK_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        chunks[data["k"]] = data
        for row in data.get("e") or []:
            rows.append(row)
    return chunks, rows


def numeric_id(rid: str):
    if ":" not in rid:
        return None
    rest = rid.split(":", 1)[1]
    return int(rest) if rest.isdigit() else None


def anchor_id(rid: str) -> str:
    # npc:6466 -> npc-6466 ; rcp:... already have sheets
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", rid).strip("-")


def index_sheets():
    """Numeric-id sheets for creatures and items (FR path is stored in the catalog)."""
    creatures, items = {}, {}
    for p in (WIKI / "fr/creatures").glob("*/index.html"):
        m = re.search(r"-(\d+)$", p.parent.name)
        if m:
            creatures[int(m.group(1))] = f"fr/creatures/{p.parent.name}/"
    for p in (WIKI / "fr/objets").glob("*/index.html"):
        m = re.search(r"-(\d+)$", p.parent.name)
        if m:
            items[int(m.group(1))] = f"fr/objets/{p.parent.name}/"
    return creatures, items


def index_atlas_markers():
    data = json.loads((WIKI / "assets/atlas/search-v49.json").read_text(encoding="utf-8"))
    return {m["id"] for m in data.get("markers") or []}


def en_zone_file_from_html(fr_file: Path):
    """Resolve the English zone page via hreflang (relative or absolute)."""
    text = fr_file.read_text(encoding="utf-8")
    m = re.search(r'<link rel="alternate" hreflang="en" href="([^"]+)"', text)
    if not m:
        return None, None
    href = m.group(1)
    if href.startswith(ORIGIN):
        path = href[len(ORIGIN):]
    else:
        base = "/" + str(fr_file.relative_to(WIKI).parent).replace("\\", "/") + "/"
        path = urljoin(base, href)
    path = path.split("#", 1)[0].split("?", 1)[0].lstrip("/")
    f = file_for(path)
    if f and f.is_file():
        url = str(f.relative_to(WIKI).parent).replace("\\", "/") + "/"
        return url, f
    return None, None


def index_zone_pages():
    """zid slug (FR atlas id) -> {fr, en paths and files}."""
    zones = {}
    for zdir in (WIKI / "fr/zones").glob("*/index.html"):
        slug = zdir.parent.name
        en_url, en_file = en_zone_file_from_html(zdir)
        zones[slug] = {
            "fr": f"fr/zones/{slug}/",
            "en": en_url,
            "fr_file": zdir,
            "en_file": en_file,
        }
    for zdir in (WIKI / "en/zones").glob("*/index.html"):
        slug = zdir.parent.name
        if slug in zones and not zones[slug]["en_file"]:
            zones[slug]["en"] = f"en/zones/{slug}/"
            zones[slug]["en_file"] = zdir
    return zones


def existing_anchors(html: str):
    """id -> folded visible name, plus folded name -> id."""
    ids = set(re.findall(r'\bid="([^"]+)"', html))
    name_to_id = {}
    for m in re.finditer(
        r'<li\b[^>]*\bid="([^"]+)"[^>]*>[\s\S]*?<strong>([\s\S]*?)</strong>',
        html,
        re.I,
    ):
        name_to_id[fold(re.sub(r"<[^>]+>", "", m.group(2)))] = m.group(1)
    return ids, name_to_id


def find_section_end(html: str, section_id: str) -> int | None:
    m = re.search(rf"<section\b[^>]*\bid=\"{re.escape(section_id)}\"", html, re.I)
    if not m:
        return None
    pos, depth = m.end(), 1
    for sm in re.finditer(r"<section\b|</section>", html[pos:], re.I):
        token = sm.group().lower()
        if token.startswith("<section"):
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return pos + sm.start()
    return None


def insert_at(html: str, index: int, snippet: str) -> str:
    return html[:index] + snippet + html[index:]


def section_for_type(typ: str, html: str) -> str | None:
    if typ in NPC_TYPES and 'id="pnj-ou-les-trouver"' in html:
        return "pnj-ou-les-trouver"
    if typ in QUEST_TYPES and 'id="quetes-liste"' in html:
        return "quetes-liste"
    if typ in OBJECT_TYPES and 'id="objets"' in html:
        return "objets"
    if typ in NPC_TYPES or typ in QUEST_TYPES or typ in OBJECT_TYPES:
        if 'id="pnj-ou-les-trouver"' in html:
            return "pnj-ou-les-trouver"
    return None


def build_subsection(lang: str, typ: str, entries: list) -> str:
    label = TYPE_LABELS.get(typ, (typ, typ))[0 if lang == "fr" else 1]
    items = []
    for rid, name in entries:
        aid = anchor_id(rid)
        items.append(f'<li id="{html.escape(aid, quote=True)}"><strong>{html.escape(name)}</strong></li>')
    h = f'<h3 class="v42-h3">{html.escape(label)} — {len(entries)}</h3>'
    return h + '<ul class="v42-npcs">' + "".join(items) + "</ul>"


def resolve_dest(row, creatures, items, markers, zones):
    """Return (kind, fr_url_or_empty). kind in sheet|zone|atlas|none.

    elite-05: a PNJ with a known zone opens the Atlas (?z=&m=). No invented pin.
    A PNJ without a zone keeps a creature sheet if one exists; otherwise none.
    Other types keep the elite-03 order (existing sheet, item/creature sheet,
    zone anchor, atlas marker).
    """
    rid, typ, fr, en, zf, ze, zid, sheet, origin = row
    nid = numeric_id(rid)
    if typ == "npc":
        if zid and zid in zones:
            atlas = "fr/guides/atlas-mondial/"
            q = urlencode({"z": zid, "m": rid, "q": fr or en or ""}, safe="")
            return "atlas", f"{atlas}?{q}"
        if nid is not None and nid in creatures:
            return "sheet", creatures[nid]
        if sheet and file_for(sheet) and "atlas-mondial" not in sheet and "world-atlas" not in sheet:
            return "sheet", sheet if sheet.endswith("/") or "#" in sheet or "?" in sheet else sheet
        return "none", ""
    if sheet:
        # already a real sheet/path; keep if the file exists
        if file_for(sheet):
            return "sheet", sheet if sheet.endswith("/") or "#" in sheet or "?" in sheet else sheet
    if typ == "item" and nid is not None and nid in items:
        return "sheet", items[nid]
    if typ in {"creature", "vendor", "trainer", "service", "transport"} and nid is not None and nid in creatures:
        return "sheet", creatures[nid]
    if typ == "creature" and nid is not None and nid in creatures:
        return "sheet", creatures[nid]
    if zid and zid in zones and zones[zid]["fr"]:
        return "zone", f"{zones[zid]['fr']}#{anchor_id(rid)}"
    if rid in markers:
        atlas = "fr/guides/atlas-mondial/"
        if zid:
            return "atlas", f"{atlas}?z={quote(zid, safe='')}&q={quote(en or fr, safe='')}&m={quote(rid, safe='')}"
        return "atlas", f"{atlas}?q={quote(en or fr, safe='')}&m={quote(rid, safe='')}"
    return "none", ""


def apply_search(rows, chunks, creatures, items, markers, zones):
    before = Counter()
    after = Counter()
    after_kind = Counter()
    after_kind_by = defaultdict(Counter)
    before_empty_by = Counter()
    # before counts
    for r in rows:
        typ = r[1]
        if r[7]:
            before[typ] += 0  # placeholder
        else:
            before_empty_by[typ] += 1
    filled_before = sum(1 for r in rows if r[7])
    empty_before = sum(1 for r in rows if not r[7])

    # First pass: destinations (zone URLs use predictable anchors; we add those ids next)
    dests = []
    zone_adds = defaultdict(lambda: defaultdict(list))  # slug -> typ -> [(rid, fr_name, en_name)]
    for r in rows:
        kind, url = resolve_dest(r, creatures, items, markers, zones)
        dests.append((kind, url))
        if kind == "zone":
            zid = r[6]
            # skip if already listed under a matching name or id — checked per language file later
            zone_adds[zid][r[1]].append((r[0], r[2] or r[3], r[3] or r[2]))

    # Add anchors on FR and EN zone pages, reuse existing id when the name already appears
    added = {"fr": 0, "en": 0, "reused": 0}
    final_url = {}  # rid -> fr url (may reuse a different existing anchor)

    for slug, by_type in zone_adds.items():
        info = zones[slug]
        for lang, key, name_idx in (("fr", "fr_file", 1), ("en", "en_file", 2)):
            path = info.get(key)
            if not path or not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            ids, name_to_id = existing_anchors(text)
            insertions = defaultdict(list)  # section_id -> snippet parts (we'll join later)
            to_insert = defaultdict(list)  # section -> list of (typ, entries)
            for typ, entries in by_type.items():
                new_entries = []
                for rid, fr_name, en_name in entries:
                    name = fr_name if lang == "fr" else en_name
                    aid = anchor_id(rid)
                    candidates = {fold(fr_name), fold(en_name), fold(name)}
                    candidates.discard("")
                    if aid in ids:
                        added["reused"] += 1
                        if lang == "fr":
                            final_url[rid] = f"{info['fr']}#{aid}"
                        continue
                    hit = next((name_to_id[c] for c in candidates if c in name_to_id), None)
                    if hit:
                        added["reused"] += 1
                        if lang == "fr":
                            final_url[rid] = f"{info['fr']}#{hit}"
                        continue
                    new_entries.append((rid, name))
                    ids.add(aid)
                    for c in candidates:
                        name_to_id[c] = aid
                    if lang == "fr":
                        final_url[rid] = f"{info['fr']}#{aid}"
                if new_entries:
                    new_entries.sort(key=lambda x: fold(x[1]))
                    sec = section_for_type(typ, text)
                    to_insert[sec].append((typ, new_entries))
            # apply from end of document so earlier indices stay valid if we compute all ends first
            planned = []
            for sec, groups in to_insert.items():
                snippet_parts = []
                for typ, entries in groups:
                    snippet_parts.append(build_subsection(lang, typ, entries))
                    added[lang] += len(entries)
                snippet = "".join(snippet_parts)
                if sec:
                    end = find_section_end(text, sec)
                    if end is not None:
                        planned.append((end, snippet))
                        continue
                # create a catalogue section before sources / confirme, else before footer
                create_id = "catalogue-recherche"
                title = "Catalogue de la zone" if lang == "fr" else "Zone catalog"
                block = (
                    f'<section id="{create_id}" aria-labelledby="{create_id}-title">'
                    f'<h2 id="{create_id}-title">{title}</h2>{snippet}</section>'
                )
                end = find_section_end(text, "sources") or find_section_end(text, "confirme")
                if end is not None:
                    planned.append((end, block))
                else:
                    # before </main> or </article> or end of body
                    m = re.search(r"</main>|</article>", text, re.I)
                    idx = m.start() if m else len(text)
                    planned.append((idx, block))
            for idx, snippet in sorted(planned, key=lambda x: -x[0]):
                text = insert_at(text, idx, snippet)
            if planned:
                path.write_text(text, encoding="utf-8")

    # Write catalog field 7
    for r, (kind, url) in zip(rows, dests):
        typ = r[1]
        if kind == "zone":
            url = final_url.get(r[0], url)
        r[7] = url
        after_kind[kind] += 1
        after_kind_by[typ][kind] += 1
        if not url:
            after[typ] += 0
        # track empty after
    empty_after_by = Counter(r[1] for r in rows if not r[7])
    filled_after = sum(1 for r in rows if r[7])
    empty_after = sum(1 for r in rows if not r[7])

    # rewrite chunks + manifest
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for k, data in chunks.items():
        data["v"] = CATALOG_VER
        payload = json.dumps({"v": CATALOG_VER, "k": k, "e": data["e"]}, ensure_ascii=False, separators=(",", ":"))
        (CHUNK_DIR / f"{k}.json").write_text(payload, encoding="utf-8")
        raw = payload.encode("utf-8")
        man["chunks"][k] = {
            "h": hashlib.sha256(raw).hexdigest()[:16],
            "n": len(data["e"]),
            "b": len(raw),
        }
    man["version"] = CATALOG_VER
    man["counts"] = dict(Counter(r[1] for r in rows))
    man["total"] = len(rows)
    man["zones"] = {
        slug: {"fr": info["fr"], "en": info["en"]}
        for slug, info in zones.items() if info.get("fr")
    }
    # keep counts as-is (same rows)
    MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    stats = {
        "rows": len(rows),
        "filled_before": filled_before,
        "empty_before": empty_before,
        "empty_before_by_type": dict(before_empty_by),
        "filled_after": filled_after,
        "empty_after": empty_after,
        "empty_after_by_type": dict(empty_after_by),
        "dest_after": dict(after_kind),
        "dest_after_by_type": {t: dict(c) for t, c in after_kind_by.items()},
        "zone_anchors_added": {"fr": added["fr"], "en": added["en"], "reused": added["reused"]},
        "max_chunk_bytes": max(c["b"] for c in man["chunks"].values()),
    }
    return stats


def is_redirect(html: str) -> bool:
    return bool(re.search(r'http-equiv=["\']refresh["\']', html, re.I))


def page_lang(rel: str) -> str:
    if rel.startswith("en/") or rel == "en/index.html":
        return "en"
    return "fr"


def other_lang_url(rel: str, html: str, lang: str | None = None) -> str | None:
    lang = lang or page_lang(rel)
    want = "en" if lang == "fr" else "fr"
    hrefs = []
    for m in re.finditer(r'<link rel="alternate" hreflang="(fr|en)" href="([^"]+)"', html):
        if m.group(1) == want:
            hrefs.append(m.group(2))
    m2 = re.search(r'<a class="wk-lang" href="([^"]+)"', html)
    if m2:
        hrefs.append(m2.group(1))
    seen = set()
    for href in hrefs:
        if href in seen:
            continue
        seen.add(href)
        if href.startswith("http"):
            absu = href
        else:
            absu = urljoin(loc_of(rel), href)
        if not absu.startswith(ORIGIN):
            continue
        path = absu[len(ORIGIN):]
        # must be the other language
        if want == "en" and not (path == "/en" or path.startswith("/en/")):
            continue
        if want == "fr" and not (path == "/fr" or path.startswith("/fr/")):
            continue
        if file_for(path):
            if absu.endswith("/") or absu.endswith("html"):
                return absu
            return absu.rstrip("/") + "/"
    return None


def seo_tags(rel: str, lang_hint: str, self_url: str, alt_url: str | None, noindex: bool) -> str:
    parts = []
    if noindex:
        parts.append('<meta name="robots" content="noindex,nofollow">')
    parts.append(f'<link rel="canonical" href="{html.escape(self_url, quote=True)}">')
    fr_url = self_url if (lang_hint == "fr" or self_url.rstrip("/").endswith("/fr") or "/fr/" in ("/" + self_url[len(ORIGIN):])) and lang_hint != "en" else alt_url
    en_url = self_url if lang_hint == "en" else alt_url
    # more reliable lang from path
    path = self_url[len(ORIGIN):] if self_url.startswith(ORIGIN) else self_url
    if path.startswith("/en/") or path == "/en":
        en_url, fr_url = self_url, alt_url
    elif path.startswith("/fr/") or path == "/fr" or path == "/":
        fr_url, en_url = (ORIGIN + "/fr/" if path == "/" else self_url), alt_url
        if path == "/":
            fr_url = ORIGIN + "/fr/"
    if fr_url:
        parts.append(f'<link rel="alternate" hreflang="fr" href="{html.escape(fr_url, quote=True)}">')
    if en_url:
        parts.append(f'<link rel="alternate" hreflang="en" href="{html.escape(en_url, quote=True)}">')
    xdef = fr_url or self_url
    parts.append(f'<link rel="alternate" hreflang="x-default" href="{html.escape(xdef, quote=True)}">')
    return "".join(parts)


def patch_heads():
    pages = list(WIKI.rglob("index.html"))
    public_indexable = []
    stay_noindex = []
    for path in pages:
        rel = str(path.relative_to(WIKI))
        text = path.read_text(encoding="utf-8")
        text = text.replace(f"?v={TOKEN_OLD}", f"?v={TOKEN_NEW}")
        redir = is_redirect(text)
        source = rel in SOURCES
        noindex = redir or source
        # determine lang
        lang = "en" if rel.startswith("en/") else "fr"
        if rel == "index.html":
            # apex aliases FR home
            self_url = ORIGIN + "/fr/"
            alt_url = ORIGIN + "/en/"
            lang = "fr"
        else:
            self_url = loc_of(rel)
            alt_url = other_lang_url(rel, text, lang)
        if noindex and redir:
            # keep existing relative canonical + noindex; just token bump (already done)
            if 'name="robots" content="noindex,nofollow"' not in text:
                text = text.replace("<head>", '<head><meta name="robots" content="noindex,nofollow">', 1)
            path.write_text(text, encoding="utf-8")
            stay_noindex.append(rel)
            continue
        # strip old robots / old alternate (relative or absolute) / old canonical (except we rebuild)
        text = re.sub(r'\s*<meta name="robots" content="noindex,nofollow">', "", text)
        text = re.sub(r'\s*<link rel="canonical" href="[^"]*">', "", text)
        text = re.sub(r'\s*<link rel="alternate" hreflang="[^"]+" href="[^"]*">', "", text)
        tags = seo_tags(rel, lang, self_url, alt_url, noindex=noindex)
        # insert after <head> or after charset/viewport block: after theme-color or after viewport
        if re.search(r'<meta name="theme-color"[^>]*>', text):
            text = re.sub(
                r'(<meta name="theme-color"[^>]*>)',
                r"\1" + tags,
                text,
                count=1,
            )
        else:
            text = re.sub(r"(<head[^>]*>)", r"\1" + tags, text, count=1, flags=re.I)
        path.write_text(text, encoding="utf-8")
        if noindex:
            stay_noindex.append(rel)
        else:
            if rel != "index.html":
                public_indexable.append((rel, self_url, alt_url))
            # apex is public but not in sitemap (canonical /fr/)
    return public_indexable, stay_noindex


def write_sitemap(public_indexable):
    # unique by canonical loc
    seen = {}
    for rel, self_url, alt_url in public_indexable:
        seen[self_url] = (rel, alt_url)
    urls = []
    for loc in sorted(seen):
        rel, alt_url = seen[loc]
        path = loc[len(ORIGIN):]
        if path.startswith("/en/"):
            fr_url, en_url = alt_url, loc
        else:
            fr_url, en_url = loc, alt_url
        xdef = fr_url or loc
        links = []
        if fr_url:
            links.append(f'<xhtml:link rel="alternate" hreflang="fr" href="{html.escape(fr_url, quote=True)}"/>')
        if en_url:
            links.append(f'<xhtml:link rel="alternate" hreflang="en" href="{html.escape(en_url, quote=True)}"/>')
        links.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{html.escape(xdef, quote=True)}"/>')
        urls.append(
            "  <url>\n"
            f"    <loc>{html.escape(loc, quote=True)}</loc>\n"
            f"    <lastmod>{LASTMOD}</lastmod>\n"
            + "".join(f"    {x}\n" for x in links)
            + "  </url>"
        )
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (WIKI / "sitemap.xml").write_text(body, encoding="utf-8")
    return len(urls)


def write_robots():
    text = """User-agent: *
Allow: /

Disallow: /community
Disallow: /community/
Disallow: /auth/
Disallow: /account
Disallow: /account/
Disallow: /notifications
Disallow: /notifications/
Disallow: /moderation
Disallow: /moderation/
Disallow: /privacy
Disallow: /privacy/

Sitemap: https://wowkipedia.com/sitemap.xml
"""
    (WIKI / "robots.txt").write_text(text, encoding="utf-8")


def bump_source_tokens():
    files = [
        ROOT / "pipeline/lib/v2/render.mjs",
        ROOT / "pipeline/scripts/generate-loot-sheets.py",
        ROOT / "pipeline/scripts/update-elite02-chrome.mjs",
        ROOT / "pipeline/scripts/rebuild-wiki-html.mjs",
        WIKI / "wk-header.js",
        WIKI / "wk-search-catalog.mjs",
    ]
    for path in files:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(TOKEN_OLD, TOKEN_NEW), encoding="utf-8")


def main():
    print("index sheets / atlas / zones / catalog…", flush=True)
    creatures, items = index_sheets()
    markers = index_atlas_markers()
    zones = index_zone_pages()
    chunks, rows = load_catalog_rows()
    print(f"  sheets creatures={len(creatures)} items={len(items)} atlas={len(markers)} zones={len(zones)} rows={len(rows)}", flush=True)

    print("search destinations + zone anchors…", flush=True)
    search_stats = apply_search(rows, chunks, creatures, items, markers, zones)
    print(json.dumps({k: search_stats[k] for k in ("filled_before", "empty_before", "filled_after", "empty_after", "dest_after", "zone_anchors_added", "max_chunk_bytes")}, ensure_ascii=False, indent=2), flush=True)

    print("SEO heads + token bump on wiki HTML…", flush=True)
    public, stay = patch_heads()
    n_urls = write_sitemap(public)
    write_robots()
    bump_source_tokens()

    seo_stats = {
        "html_pages": len(list(WIKI.rglob("index.html"))),
        "sitemap_urls": n_urls,
        "stay_noindex": stay,
        "apex_canonical": ORIGIN + "/fr/",
        "token": TOKEN_NEW,
    }
    out = {"search": search_stats, "seo": seo_stats}
    Path("/tmp/elite03-stats.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "tests/v491-design/elite-03-stats.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(seo_stats, ensure_ascii=False, indent=2), flush=True)
    print("done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
