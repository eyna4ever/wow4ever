#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build elite-06 encyclopedia list pages (not detail sheets).

Injects wk-ency.css, strips decorative list illustrations, converts
illustrated cards / compact rows to adaptive tables, wraps existing
tables, fixes the FR rail label, and adds a reusable filter when
missing. Preserves title/description/canonical/hreflang/JSON-LD.
Does not invent data. Does not rewrite detail fiches.
"""
from __future__ import annotations

import json
import re
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
TOKEN = "491e13"
OUT_JSON = WIKI / "assets/dashboard/ency-491e13.json"

LIST_INDEXES = [
    ("fr", "encyclopedie"),
    ("en", "encyclopedia"),
    ("fr", "le-jeu"),
    ("en", "the-game"),
    ("fr", "wiki"),
    ("en", "wiki"),
    ("fr", "zones"),
    ("en", "zones"),
    ("fr", "donjons-raids"),
    ("en", "dungeons-raids"),
    ("fr", "creatures"),
    ("en", "creatures"),
    ("fr", "objets"),
    ("en", "items"),
    ("fr", "quetes"),
    ("en", "quests"),
    ("fr", "metiers"),
    ("en", "professions"),
    ("fr", "classes"),
    ("en", "classes"),
    ("fr", "races"),
    ("en", "races"),
    ("fr", "guides"),
    ("en", "guides"),
    ("fr", "glossaire"),
    ("en", "glossary"),
    ("fr", "jcj"),
    ("en", "pvp"),
]

EXTRA_LISTS = [
    WIKI / "fr/zones/liste-des-zones/index.html",
    WIKI / "en/zones/zone-list/index.html",
]

DECO_ALT = re.compile(
    r"ambiance|ne constitue pas une source|not a source|does not constitute",
    re.I,
)

CARD_RE = re.compile(r'<a class="v2-card" href="([^"]+)"[^>]*>([\s\S]*?)</a>', re.I)
ROW_RE = re.compile(
    r'<li>\s*<a class="v39-row" href="([^"]+)"[^>]*>([\s\S]*?)</a>\s*</li>',
    re.I,
)
CARDS_BLOCK = re.compile(r'<div class="v2-cards[^"]*">([\s\S]*?)</div>', re.I)
ROWS_BLOCK = re.compile(r'<ul class="v39-rows">([\s\S]*?)</ul>', re.I)


def extract_seo(raw: str) -> dict:
    jsonld = re.findall(r'<script type="application/ld\+json">[\s\S]*?</script>', raw)
    title = re.search(r"<title>([^<]+)", raw)
    desc = re.search(r'name="description" content="([^"]*)"', raw)
    can = re.search(r'rel="canonical" href="([^"]+)"', raw)
    return {
        "title": title.group(1) if title else "",
        "description": desc.group(1) if desc else "",
        "canonical": can.group(1) if can else "",
        "hreflang": re.findall(r'rel="alternate" hreflang="([^"]+)" href="([^"]+)"', raw),
        "jsonld": jsonld,
    }


def assert_seo(new: str, seo: dict, path: Path) -> None:
    if seo["title"]:
        assert f'<title>{seo["title"]}</title>' in new, f"title changed in {path}"
    if seo["description"]:
        assert f'content="{seo["description"]}"' in new, f"description changed in {path}"
    if seo["canonical"]:
        assert f'href="{seo["canonical"]}"' in new, f"canonical changed in {path}"
    for hl, href in seo["hreflang"]:
        assert f'hreflang="{hl}" href="{href}"' in new, f"hreflang {hl} changed in {path}"
    for block in seo["jsonld"]:
        assert block in new, f"json-ld changed in {path}"


def text_of(html: str) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", html))).strip()


def parse_card_or_row(href: str, inner: str) -> dict:
    title_m = re.search(r"<strong>([\s\S]*?)</strong>", inner)
    title = text_of(title_m.group(1) if title_m else "")
    summary_m = re.search(r'class="(?:v2-card-text|v39-row-text)"[^>]*>([\s\S]*?)</span>', inner)
    summary = text_of(summary_m.group(1) if summary_m else "")
    time_m = re.search(r'<time datetime="([^"]+)">([^<]+)', inner)
    tag_m = re.search(r'class="v2-tag[^"]*">([^<]+)', inner)
    meta_m = re.search(r'class="v2-card-meta"[^>]*>([\s\S]*?)</span>', inner)
    return {
        "href": href,
        "title": title or href.rstrip("/").split("/")[-1],
        "summary": summary,
        "date": time_m.group(1) if time_m else "",
        "date_label": time_m.group(2) if time_m else "",
        "tag": text_of(tag_m.group(1)) if tag_m else "",
        "meta": text_of(meta_m.group(1) if meta_m else ""),
    }


def item_key(it: dict) -> str:
    return " ".join((it["title"] + " " + it["summary"] + " " + it["tag"]).casefold().split())


def render_table(items: list[dict], lang: str) -> str:
    has_sum = any(it["summary"] for it in items)
    has_date = any(it["date"] or it["meta"] for it in items)
    has_tag = any(it["tag"] for it in items)
    name_l = "Name" if lang == "en" else "Nom"
    sum_l = "Summary" if lang == "en" else "Résumé"
    date_l = "Date" if lang == "en" else "Date"
    tag_l = "Type" if lang == "en" else "Type"
    head = f"<th scope=\"col\">{escape(name_l)}</th>"
    if has_tag:
        head += f"<th scope=\"col\">{escape(tag_l)}</th>"
    if has_sum:
        head += f"<th scope=\"col\">{escape(sum_l)}</th>"
    if has_date:
        head += f"<th scope=\"col\">{escape(date_l)}</th>"
    rows = []
    for it in items:
        key = escape(item_key(it), quote=True)
        row = (
            f'<tr data-ency-item="{key}">'
            f'<th scope="row"><a href="{escape(it["href"], quote=True)}">{escape(it["title"])}</a></th>'
        )
        if has_tag:
            row += f'<td>{escape(it["tag"]) if it["tag"] else "—"}</td>' if False else (
                f'<td>{escape(it["tag"])}</td>' if it["tag"] else "<td></td>"
            )
        if has_sum:
            row += f'<td>{escape(it["summary"])}</td>' if it["summary"] else "<td></td>"
        if has_date:
            if it["date"]:
                row += (
                    f'<td><time datetime="{escape(it["date"], quote=True)}">'
                    f'{escape(it["date_label"] or it["date"])}</time></td>'
                )
            elif it["meta"]:
                row += f'<td>{escape(it["meta"])}</td>'
            else:
                row += "<td></td>"
        row += "</tr>"
        rows.append(row)
    return (
        f'<div class="wk-table-wrap" data-ency-group="list">'
        f'<table class="wk-ds-table"><thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def convert_cards(html: str, lang: str) -> tuple[str, int]:
    n = 0

    def repl(m: re.Match) -> str:
        nonlocal n
        items = [parse_card_or_row(c.group(1), c.group(2)) for c in CARD_RE.finditer(m.group(0))]
        if not items:
            return m.group(0)
        n += len(items)
        return render_table(items, lang)

    return CARDS_BLOCK.sub(repl, html), n


def convert_rows(html: str, lang: str) -> tuple[str, int]:
    n = 0

    def repl(m: re.Match) -> str:
        nonlocal n
        items = [parse_card_or_row(c.group(1), c.group(2)) for c in ROW_RE.finditer(m.group(0))]
        if not items:
            return m.group(0)
        n += len(items)
        return render_table(items, lang)

    return ROWS_BLOCK.sub(repl, html), n


def strip_decorative(html: str) -> tuple[str, int]:
    removed = 0
    html, n_lead = re.subn(r'<a class="v2-lead-img"[^>]*>[\s\S]*?</a>', "", html)
    removed += n_lead
    html, n_span = re.subn(r'<span class="v2-card-img">[\s\S]*?</span>', "", html)
    removed += n_span

    def drop_deco_picture(m: re.Match) -> str:
        nonlocal removed
        if DECO_ALT.search(m.group(0)):
            removed += 1
            return ""
        return m.group(0)

    html = re.sub(r"<picture>[\s\S]*?</picture>", drop_deco_picture, html)
    html = re.sub(
        r'<figure class="v39-figure">\s*<figcaption>[^<]*(ambiance|ne constitue pas une source|not a source)[^<]*</figcaption>\s*</figure>',
        "",
        html,
        flags=re.I,
    )
    if removed and "v2-art-note" in html:
        html = re.sub(r'<p class="v2-art-note">[\s\S]*?</p>', "", html)
    return html, removed


def wrap_tables(html: str) -> str:
    start = html.find("<main")
    end = html.find("</main>")
    if start < 0 or end < 0:
        return html
    main = html[start:end]

    def wrap(m: re.Match) -> str:
        before = main[max(0, m.start() - 48) : m.start()]
        if "wk-table-wrap" in before:
            return m.group(0)
        return f'<div class="wk-table-wrap">{m.group(0)}</div>'

    main2 = re.sub(r"<table\b[\s\S]*?</table>", wrap, main)
    return html[:start] + main2 + html[end:]


def inject_css(html: str, path: Path) -> str:
    rel = Path(*([".."] * (len(path.relative_to(WIKI).parts) - 1))) / f"wk-ency.css?v={TOKEN}"
    href = rel.as_posix()
    html = re.sub(r'<link rel="stylesheet" href="[^"]*wk-ency\.css[^"]*">\n?', "", html)
    needle_m = re.search(r'<link rel="stylesheet" href="[^"]*wk-design\.css[^"]*">', html)
    if not needle_m:
        raise SystemExit(f"wk-design.css link missing in {path}")
    link = f'<link rel="stylesheet" href="{href}">'
    return html.replace(needle_m.group(0), needle_m.group(0) + "\n" + link, 1)


def add_body_class(html: str) -> str:
    def repl(m: re.Match) -> str:
        tag = m.group(0)
        if "wk-elite-ency" in tag:
            return tag
        if 'class="' in tag:
            return tag.replace('class="', 'class="wk-elite-ency ', 1)
        return tag[:-1] + ' class="wk-elite-ency">'

    return re.sub(r"<body[^>]*>", repl, html, count=1)


def add_filter(html: str, lang: str) -> str:
    if "data-wk-ency-filter" in html:
        return html
    placeholder = (
        "Filter this list…"
        if lang == "en"
        else "Filtrer cette liste…"
    )
    label = "Filter the list" if lang == "en" else "Filtrer la liste"
    form = (
        f'<form class="wk-ency-filter" role="search" id="wk-ency-filter-form" data-wk-ency-filter>'
        f'<label class="visually-hidden" for="wk-ency-filter">{escape(label)}</label>'
        f'<input id="wk-ency-filter" type="search" maxlength="80" autocomplete="off" '
        f'placeholder="{escape(placeholder, quote=True)}">'
        f"</form><p class=\"wk-ency-filter-status\" role=\"status\" aria-live=\"polite\"></p>"
    )
    # Insert inside <main>, after in-page tabs or the page header — never after the site <header>.
    main = html.find("<main")
    scope_from = html.find(">", main) + 1 if main >= 0 else 0
    tabs = html.find('<nav class="v39-tabs"', scope_from)
    if tabs >= 0:
        close = html.find("</nav>", tabs)
        if close > 0:
            close += len("</nav>")
            return html[:close] + form + html[close:]
    pagehead = re.search(r'<header class="(?:v39-pagehead|v2-pagehead)"[\s\S]*?</header>', html[scope_from:])
    if pagehead:
        end = scope_from + pagehead.end()
        return html[:end] + form + html[end:]
    h1 = re.search(r"<h1[^>]*>[\s\S]*?</h1>", html[scope_from:])
    if h1:
        end = scope_from + h1.end()
        lede = re.match(r'\s*<p class="(?:v39-lede|v2-lede)">[\s\S]*?</p>', html[end:])
        if lede:
            end += lede.end()
        return html[:end] + form + html[end:]
    return html


def annotate_wiki_az(html: str) -> str:
    """Add data-ency-group / data-ency-item so the shared filter works on A–Z."""

    def sec(m: re.Match) -> str:
        chunk = m.group(0)
        if "data-ency-group" not in chunk:
            chunk = chunk.replace("<section ", '<section data-ency-group="az" ', 1)
        def li(lm: re.Match) -> str:
            inner = lm.group(0)
            if "data-ency-item" in inner:
                return inner
            key = escape(" ".join(text_of(inner).casefold().split()), quote=True)
            return inner.replace("<li>", f'<li data-ency-item="{key}">', 1)
        return re.sub(r"<li>[\s\S]*?</li>", li, chunk)

    return re.sub(r'<section class="v2-index-sec"[\s\S]*?</section>', sec, html)


def annotate_ency_home_already_ok(html: str) -> str:
    return html


def fix_fr_toggle(html: str, lang: str) -> str:
    if lang != "fr":
        return html
    return html.replace(
        "</svg><span>Encyclopedia</span></button>",
        "</svg><span>Encyclopédie</span></button>",
    )


def css_depth(path: Path) -> str:
    return "/".join([".."] * (len(path.relative_to(WIKI).parts) - 1))


def process(path: Path, lang: str) -> dict:
    raw = path.read_text(encoding="utf-8")
    seo = extract_seo(raw)
    new = raw
    new, n_cards = convert_cards(new, lang)
    new, n_rows = convert_rows(new, lang)
    new, n_deco = strip_decorative(new)
    new = wrap_tables(new)
    new = add_filter(new, lang)
    if path.parent.name == "wiki" and path.name == "index.html":
        new = annotate_wiki_az(new)
    new = add_body_class(new)
    new = inject_css(new, path)
    new = fix_fr_toggle(new, lang)
    assert_seo(new, seo, path)
    # do not leave decorative list images in main
    main = new[new.find("<main") : new.find("</main>")]
    deco_left = len(DECO_ALT.findall(main))
    path.write_text(new, encoding="utf-8")
    return {
        "path": str(path.relative_to(ROOT)),
        "cards_to_table": n_cards,
        "rows_to_table": n_rows,
        "deco_stripped": n_deco,
        "deco_left_in_main": deco_left,
        "seo": {k: seo[k] for k in ("title", "description", "canonical")},
    }


def main() -> None:
    reports = []
    for lang, folder in LIST_INDEXES:
        path = WIKI / lang / folder / "index.html"
        if not path.is_file():
            raise SystemExit(f"missing {path}")
        reports.append(process(path, lang))
    for path in EXTRA_LISTS:
        if not path.is_file():
            raise SystemExit(f"missing {path}")
        lang = "en" if "/en/" in str(path) else "fr"
        reports.append(process(path, lang))
    payload = {"token": TOKEN, "pages": reports, "count": len(reports)}
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"count": len(reports), "pages": [r["path"] for r in reports]}, indent=2))
    print("deco/cards", [(r["path"], r["cards_to_table"], r["rows_to_table"], r["deco_stripped"], r["deco_left_in_main"]) for r in reports])


if __name__ == "__main__":
    main()
