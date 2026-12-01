#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build compact, image-free news indexes (etape 05) from real articles.

Rewrites wiki/fr/actualites/index.html and wiki/en/news/index.html
<mains> lists only. Preserves title, description, canonical, hreflang.
Removes decorative <figure class="v39-figure"> from news article pages.
Does not invent data. The merge stub is not listed as a distinct article.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
TOKEN = "491e12"
OUT_JSON = WIKI / "assets/dashboard/news-491e11.json"

# Pages that are merge/redirect stubs, not distinct articles.
MERGE_SLUGS = {
    "fr": {"podcast-wow-forever-la-technique"},
    "en": {"wow-forever-podcast-all-about-tech"},
}

# Existing "Fiches" grouping on the public index (not invented).
FICHE_SLUGS = {
    "fr": [
        "abonnement-et-acces-au-jeu",
        "lancement-mondial-annonce",
        "traits-raciaux-derniere-passe-avant-le-lancement-26-27-octobre",
    ],
    "en": [
        "subscription-and-game-access",
        "announced-worldwide-launch",
        "racial-traits-final-pass-before-launch-october-26-27",
    ],
}


def parse_sources(html):
    out = []
    for m in re.finditer(r'<li id="source-\d+">([\s\S]*?)</li>', html):
        chunk = m.group(1)
        a = re.search(r'<a href="(https?://[^"]+)"[^>]*>([^<]+)</a>', chunk)
        if not a:
            continue
        item = {"href": a.group(1), "label": a.group(2).strip()}
        d = re.search(
            r'(?:published|publi\w*)(?:\s+le)?\s*<time datetime="([^"]+)">([^<]+)',
            chunk,
            re.I,
        )
        if d:
            item["date"] = d.group(1)
            item["date_label"] = d.group(2)
        out.append(item)
    return out


def first_p(html):
    m = re.search(r'<section[^>]*id="introduction"[\s\S]*?<p>([\s\S]*?)</p>', html)
    if not m:
        m = re.search(r'<p>([\s\S]*?)</p>', html)
    if not m:
        return ""
    text = re.sub(r"<[^>]+>", "", m.group(1))
    text = re.sub(r"\[\d+\]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 240:
        text = text[:237].rsplit(" ", 1)[0] + "\u2026"
    return text


def article_display_date(html):
    patterns = [
        r'<dt>Date de l.{0,20}nement</dt>\s*<dd><time datetime="([^"]+)">([^<]+)',
        r'<dt>Event date</dt>\s*<dd><time datetime="([^"]+)">([^<]+)',
        r'(?:published|publi(?:&eacute;|\u00e9|e)e?) <time datetime="([^"]+)">([^<]+)',
        r'Publi(?:&eacute;|\u00e9|e) le <time datetime="([^"]+)">([^<]+)',
        r'<dt>Mis \u00e0 jour</dt>\s*<dd><time datetime="([^"]+)">([^<]+)',
        r'<dt>Updated</dt>\s*<dd><time datetime="([^"]+)">([^<]+)',
    ]
    for pat in patterns:
        m = re.search(pat, html, re.I)
        if m:
            return m.group(1), m.group(2)
    times = re.findall(r'<time datetime="([^"]+)">([^<]+)</time>', html)
    return (times[0] if times else ("", ""))


def article_meta(path):
    html = path.read_text(encoding="utf-8")
    title_m = re.search(r'<h1[^>]*id="page-title"[^>]*>([^<]+)', html) or re.search(r"<title>([^<]+)", html)
    title = title_m.group(1).replace(" \u2014 Wowkipedia", "").replace(" — Wowkipedia", "").strip() if title_m else path.parent.name
    title = title.replace("&quot;", '"')
    kicker_m = re.search(r'v2-kicker">([^<]+)', html)
    kicker = kicker_m.group(1).strip() if kicker_m else ""
    typ_m = re.search(r"<dt>Type</dt>\s*<dd>([\s\S]*?)</dd>", html)
    typ = re.sub(r"<[^>]+>", "", typ_m.group(1)).strip() if typ_m else ""
    date, date_label = article_display_date(html)
    return {
        "title": title,
        "kicker": kicker,
        "type": typ,
        "date": date,
        "date_label": date_label,
        "summary": first_p(html),
        "sources": parse_sources(html)[:2],
        "canonical": (re.search(r'rel="canonical" href="([^"]+)"', html) or type("", (), {"group": lambda s, i: ""})).group(1) if False else (
            re.search(r'rel="canonical" href="([^"]+)"', html).group(1) if re.search(r'rel="canonical" href="([^"]+)"', html) else ""
        ),
        "is_merge": bool(re.search(r"fusionn|has been merged|This page has been merged", html, re.I)),
    }


def index_dates(index_html, lang):
    """Dates already published on the public index (card/lead time).

    After etape 05 the compact index no longer has v2-card markup, so a
    rebuild falls back to the frozen card dates harvested from the
    illustrated index (wiki/assets/dashboard/news-index-card-dates.json).
    """
    out = {}
    for m in re.finditer(
        r'<a class="v2-card" href="([^"]+)"[\s\S]*?datetime="([^"]+)">([^<]+)',
        index_html,
    ):
        slug = m.group(1).rstrip("/").split("/")[-1]
        out[slug] = (m.group(2), m.group(3))
    if out:
        return out
    frozen = WIKI / "assets/dashboard/news-index-card-dates.json"
    if frozen.is_file():
        data = json.loads(frozen.read_text(encoding="utf-8"))
        for slug, rec in (data.get(lang) or {}).items():
            out[slug] = (rec["date"], rec["date_label"])
    return out


# Colors are assigned only from real labels already on the article
# (kicker / type). No category names are invented.
_CAT_KNOWN = {
    "actualités": "is-news",
    "actualité": "is-news",
    "news": "is-news",
    "bien débuter": "is-guide",
    "getting started": "is-guide",
    "guide": "is-guide",
    "communauté": "is-community",
    "community": "is-community",
}
_CAT_PALETTE = ("is-news", "is-update", "is-guide", "is-community", "is-red", "is-orange")


def cat_class(label):
    key = " ".join((label or "").casefold().split())
    if key in _CAT_KNOWN:
        return _CAT_KNOWN[key]
    if not key:
        return "is-news"
    return _CAT_PALETTE[sum(map(ord, key)) % len(_CAT_PALETTE)]


def collect_articles(lang):
    folder = "actualites" if lang == "fr" else "news"
    index_html = (WIKI / lang / folder / "index.html").read_text(encoding="utf-8")
    listed_dates = index_dates(index_html, lang)
    items = []
    skipped = []
    for p in sorted((WIKI / lang / folder).glob("*/index.html")):
        slug = p.parent.name
        meta = article_meta(p)
        if slug in MERGE_SLUGS[lang] or meta["is_merge"]:
            skipped.append({"slug": slug, "reason": "merge-stub", "canonical": meta.get("canonical", "")})
            continue
        if listed_dates.get(slug):
            meta["date"], meta["date_label"] = listed_dates[slug]
            meta["date_origin"] = "index"
        else:
            meta["date_origin"] = "article"
        meta["slug"] = slug
        meta["href"] = f"../../{lang}/{folder}/{slug}/"
        items.append(meta)
    items.sort(key=lambda x: (x.get("date") or "", x.get("slug") or ""), reverse=True)
    return items, skipped, listed_dates


def render_row(it, t_source_on):
    cat = it.get("kicker") or it.get("type") or ""
    meta = []
    if it.get("date"):
        meta.append(f'<time datetime="{escape(it["date"])}">{escape(it["date_label"] or it["date"])}</time>')
    for src in it.get("sources") or []:
        try:
            host = urlparse(src["href"]).netloc or src["label"]
        except Exception:
            host = src["label"]
        bits = [
            f'<a href="{escape(src["href"])}" rel="noopener noreferrer" '
            f'title="{escape(src["label"])}">{escape(host)}</a>'
        ]
        if src.get("date"):
            bits.append(
                f'<span class="wk-ds-meta-date" title="{escape(t_source_on)}">'
                f'<time datetime="{escape(src["date"])}">{escape(src.get("date_label") or src["date"])}</time>'
                f'</span>'
            )
        meta.append(f'<span class="wk-ds-source">{"".join(bits)}</span>')
    pub = meta[0] if meta and meta[0].startswith("<time") else ""
    sources = meta[1:] if pub else meta
    src_html = f'<div class="wk-ds-sources">{"".join(sources)}</div>' if sources else ""
    summary = f'<p>{escape(it["summary"])}</p>' if it.get("summary") else ""
    cat_html = f'<span class="wk-ds-cat {cat_class(cat)}">{escape(cat)}</span>' if cat else ""
    return (
        f'<article class="wk-ds-news">'
        f"{cat_html}"
        f'<div class="wk-ds-meta">{pub}{src_html}</div>'
        f'<div class="wk-ds-news-content">'
        f'<a class="wk-ds-news-title" href="{escape(it["href"])}">{escape(it["title"])}</a>'
        f"{summary}</div></article>"
    )


def extract_seo(raw):
    jsonld = re.findall(r'<script type="application/ld\+json">[\s\S]*?</script>', raw)
    return {
        "title": re.search(r"<title>([^<]+)", raw).group(1),
        "description": re.search(r'name="description" content="([^"]*)"', raw).group(1),
        "canonical": re.search(r'rel="canonical" href="([^"]+)"', raw).group(1),
        "hreflang": re.findall(r'rel="alternate" hreflang="([^"]+)" href="([^"]+)"', raw),
        "jsonld": jsonld,
    }


def assert_seo(new, seo):
    assert f'<title>{seo["title"]}</title>' in new, "title changed"
    assert f'content="{seo["description"]}"' in new, "description changed"
    assert f'href="{seo["canonical"]}"' in new, "canonical changed"
    for hl, href in seo["hreflang"]:
        assert f'hreflang="{hl}" href="{href}"' in new, f"hreflang {hl} changed"
    for block in seo["jsonld"]:
        assert block in new, "json-ld changed"


def patch_index(lang, items):
    folder = "actualites" if lang == "fr" else "news"
    path = WIKI / lang / folder / "index.html"
    raw = path.read_text(encoding="utf-8")
    seo = extract_seo(raw)
    if lang == "fr":
        t_all, t_fiches, t_source_on = "Articles", "Fiches", "Date originale de la source"
        t_note = (
            "Liste compl\u00e8te des articles publi\u00e9s dans cette rubrique, "
            "du plus r\u00e9cent au plus ancien. Une page fusionn\u00e9e "
            "(redirection) n\u2019est pas reprise comme article distinct."
        )
    else:
        t_all, t_fiches, t_source_on = "Articles", "Reference sheets", "Original source date"
        t_note = (
            "Complete list of articles published in this section, newest first. "
            "A merged (redirect) page is not listed as a distinct article."
        )

    rows = "".join(f"<li>{render_row(it, t_source_on)}</li>" for it in items)
    fiche_items = [it for it in items if it["slug"] in FICHE_SLUGS[lang]]
    # keep the existing index order for the fiche grouping
    order = {s: i for i, s in enumerate(FICHE_SLUGS[lang])}
    fiche_items.sort(key=lambda x: order.get(x["slug"], 99))
    fiche_rows = "".join(f"<li>{render_row(it, t_source_on)}</li>" for it in fiche_items)

    tabs = (
        f'<nav class="v39-tabs" aria-label="{"Sections de la page" if lang=="fr" else "Page sections"}">'
        f"<ul>"
        f'<li><a href="#apercu">{"Aper\u00e7u" if lang=="fr" else "Overview"}</a></li>'
        f'<li><a href="#articles">{t_all} ({len(items)})</a></li>'
        f'<li><a href="#fiches">{t_fiches} ({len(fiche_items)})</a></li>'
        f"</ul></nav>"
    )
    body = (
        f'{tabs}'
        f'<div class="wk-news-index wk-ds-shell" id="apercu">'
        f'<section class="wk-news-section" id="articles" aria-labelledby="more-title">'
        f'<h2 id="more-title" class="wk-ds-box-title">{t_all}</h2>'
        f'<p class="wk-ds-note">{escape(t_note)}</p>'
        f'<ul class="wk-news-list">{rows}</ul>'
        f"</section>"
        f'<section class="wk-news-section" id="fiches" aria-labelledby="notices-title">'
        f'<h2 id="notices-title" class="wk-ds-box-title">{t_fiches}</h2>'
        f'<ul class="wk-news-list">{fiche_rows}</ul>'
        f"</section>"
        f"</div>"
    )

    # Replace from the tabs (or lead) through the art-note, leaving the sidebar.
    start = raw.find('<nav class="v39-tabs"')
    if start < 0:
        raise SystemExit(f"tabs not found in {path}")
    end_note = raw.find('<p class="v2-art-note">')
    if end_note > start:
        end = raw.find("</p>", end_note) + len("</p>")
    elif 'id="wk-news-index"' in raw or 'class="wk-news-index' in raw:
        # already rewritten: replace from tabs through the news index wrapper
        i = raw.find('wk-news-index', start)
        # find the closing of the wrapper then stop before the side nav
        end = raw.find('<nav class="v39-side', start)
        if end < start:
            raise SystemExit(f"side nav not found in {path}")
        # include nothing of the side nav; drop the wrapper's closing divs immediately before it
        # Keep a single closer: the original structure is ...</div>  (v39-main) <nav side>
        # After first build, body ends with </div> (wk-news-index) and the previous leftover close of v39-main may follow.
        # Find the last </div> before the side nav and start replacement so side nav is untouched.
    else:
        end = raw.find('<nav class="v39-side', start)
        if end < start:
            raise SystemExit(f"end of list not found in {path}")
    end = raw.find('<nav class="v39-side', start)
    if end < start:
        raise SystemExit(f"side nav not found in {path}")
    # Close .v39-main before the encyclopedia rail so the rail is a grid
    # sibling (left column on desktop), not a block after the list.
    new = raw[:start] + body + "</div>" + raw[end:]
    if lang == "fr":
        new = new.replace(
            "</svg><span>Encyclopedia</span></button>",
            "</svg><span>Encyclopédie</span></button>",
            1,
        )


    css_href = f"../../wk-news.css?v={TOKEN}"
    new = re.sub(r'<link rel="stylesheet" href="[^"]*wk-news\.css[^"]*">\n?', "", new)
    needle = '<link rel="stylesheet" href="../../wk-design.css?v=491e08">'
    if needle not in new:
        raise SystemExit(f"wk-design.css link not found in {path}")
    new = new.replace(needle, needle + "\n" + f'<link rel="stylesheet" href="{css_href}">', 1)

    assert_seo(new, seo)
    # no images in the new list region
    list_chunk = new[new.find("wk-news-index"): new.find("</main>")]
    assert "<img" not in list_chunk, "image leaked into the news list"
    assert "v2-card-img" not in list_chunk
    path.write_text(new, encoding="utf-8")
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "seo": {k: seo[k] for k in ("title", "description", "canonical")}, "count": len(items)}


DECO_FIG = re.compile(
    r'<figure class="v39-figure">[\s\S]*?</figure>',
    re.I,
)


def is_decorative_figure(chunk):
    low = chunk.lower()
    return (
        "ambiance" in low
        or "ne constitue pas une source" in low
        or "not a source" in low
        or "art-news" in low
        or "art-ar" in low
    )


def strip_article_figures():
    removed = []
    for lang, folder in (("fr", "actualites"), ("en", "news")):
        for p in (WIKI / lang / folder).glob("*/index.html"):
            raw = p.read_text(encoding="utf-8")
            seo = extract_seo(raw)
            new, n = DECO_FIG.subn(lambda m: "" if is_decorative_figure(m.group(0)) else m.group(0), raw)
            if n:
                # also drop leftover empty title-panel extra spacing is CSS's job
                assert_seo(new, seo)
                # do not strip images outside main by accident: figures were only in main
                p.write_text(new, encoding="utf-8")
                removed.append({"path": str(p.relative_to(ROOT)), "figures": n})
    return removed


def main():
    report = {"token": TOKEN, "langs": {}}
    for lang in ("fr", "en"):
        items, skipped, listed_dates = collect_articles(lang)
        info = patch_index(lang, items)
        report["langs"][lang] = {
            "index": info,
            "articles": [
                {"slug": it["slug"], "date": it["date"], "date_origin": it["date_origin"], "title": it["title"], "sources": len(it["sources"])}
                for it in items
            ],
            "skipped_merges": skipped,
            "previously_on_index_dates": {k: v[0] for k, v in listed_dates.items()},
            "added_to_list": [it["slug"] for it in items if it["date_origin"] == "article"],
        }
    report["figures_removed"] = strip_article_figures()
    report["discrepancy"] = {
        "folders_fr": 21,
        "folders_en": 21,
        "old_index_unique_slugs": 18,
        "old_visible_list_and_tile": 16,
        "now_listed": 20,
        "omitted": "1 merge/redirect stub per language (FR: podcast-wow-forever-la-technique, EN: wow-forever-podcast-all-about-tech). Not a distinct article.",
        "added": "2 real articles that were published but missing from the list (starter guide, returning-players guide). Discord and official podcast already appeared in the footer only; they are now in the chronological list as well if they have a real article page.",
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"json": str(OUT_JSON.relative_to(ROOT)), "fr": report["langs"]["fr"]["index"], "en": report["langs"]["en"]["index"], "figures": len(report["figures_removed"]), "added_fr": report["langs"]["fr"]["added_to_list"], "skipped_fr": report["langs"]["fr"]["skipped_merges"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
