#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the ELITE homepage dashboard (etape 04) from real published data.

Deterministic: reads catalog-v49.json, counts wiki folders, parses news
articles and existing portal dates. Rewrites only the <main> of
wiki/fr/index.html, wiki/en/index.html and wiki/index.html.
Does not change title, description, canonical or hreflang.
"""
from __future__ import annotations

import json
import re
from html import escape
from urllib.parse import urlparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
TOKEN = "491e10"
OUT_JSON = WIKI / "assets/dashboard/dashboard-491e10.json"

ICONS = {
    "zones": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m3 19 6-11 4 6 3-4 5 9z"/><path d="M14.5 6.5a1.6 1.6 0 1 0 0-.1"/></svg>',
    "dungeons": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 21V10a7 7 0 0 1 14 0v11"/><path d="M9 21v-7a3 3 0 0 1 6 0v7M3 21h18"/></svg>',
    "creatures": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 14c-2 0-3-1.5-3-3s1-2 2-2M17 14c2 0 3-1.5 3-3s-1-2-2-2"/><path d="M8 7c0-1.5 1-3 1.5-3S11 5.5 11 7M13 7c0-1.5 1-3 1.5-3S16 5.5 16 7"/><path d="M7 15c0 3 2.2 5 5 5s5-2 5-5-2.2-5-5-5-5 2-5 5z"/></svg>',
    "professions": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M14 4a4 4 0 0 0 4.8 5.2L20 10l-2 2-6.5-6.5 2-2z"/><path d="M12.5 7.5 4 16a2.1 2.1 0 0 0 3 3l8.5-8.5"/></svg>',
    "items": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 4h10l3 5-8 11L4 9z"/><path d="M4 9h16M9.5 4 12 9l2.5-5M12 9v11"/></svg>',
    "quests": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 4h10a2 2 0 0 1 2 2v1H9"/><path d="M9 7v11a2 2 0 0 1-4 0v-2h4M9 18h8a2 2 0 0 0 2-2V7"/><path d="M12 10.5h4M12 13.5h4"/></svg>',
    "pvp": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m4 4 9 9M4 4h4M4 4v4M20 4l-9 9M20 4h-4M20 4v4"/><path d="m8 16-3 3M16 16l3 3M7 14l3 3M17 14l-3 3"/></svg>',
    "news": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 4h11a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V8"/><path d="M9 8h7M9 12h7M9 16h4"/></svg>',
    "classes": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3 5 7v4c0 5 3 8 7 10 4-2 7-5 7-10V7z"/></svg>',
    "races": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="8" r="3.2"/><path d="M5 20c1.2-3.4 3.8-5 7-5s5.8 1.6 7 5"/></svg>',
    "guides": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 6c3-1 6-1 8 1 2-2 5-2 8-1v12c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 7v12"/></svg>',
    "glossary": '<svg class="wk-ds-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 5h10v14H7z"/><path d="M9 8h6M9 12h6M9 16h3"/></svg>',
}

SECTIONS = [
    ("zones", "zones", "zones", "zones", "Zones", "Zones", [("zone", "zones", "zones")]),
    ("dungeons", "dungeons", "donjons-raids", "dungeons-raids", "Donjons et raids", "Dungeons and raids", [("instance", "instances", "instances")]),
    ("creatures", "creatures", "creatures", "creatures", "Creatures", "Creatures",
     [("creature", "creatures", "creatures"), ("npc", "PNJ", "NPCs")]),
    ("items", "items", "objets", "items", "Objets", "Items", [("item", "objets", "items")]),
    ("quests", "quests", "quetes", "quests", "Quetes", "Quests", [("quest", "quetes", "quests")]),
    ("professions", "professions", "metiers", "professions", "Metiers", "Professions", []),
    ("pvp", "pvp", "jcj", "pvp", "JcJ", "PvP", []),
    ("news", "news", "actualites", "news", "Actualites", "News", []),
    ("classes", "classes", "classes", "classes", "Classes", "Classes", []),
    ("races", "races", "races", "races", "Races", "Races", []),
    ("guides", "guides", "guides", "guides", "Guides", "Guides", []),
    ("glossary", "glossary", "glossaire", "glossary", "Glossaire", "Glossary", []),
]

# Proper typography applied in I18N / labels below (accents).
SECTION_LABELS = {
    "fr": {
        "zones": "Zones",
        "dungeons": "Donjons et raids",
        "creatures": "Cr\u00e9atures",
        "items": "Objets",
        "quests": "Qu\u00eates",
        "professions": "M\u00e9tiers",
        "pvp": "JcJ",
        "news": "Actualit\u00e9s",
        "classes": "Classes",
        "races": "Races",
        "guides": "Guides",
        "glossary": "Glossaire",
    },
    "en": {
        "zones": "Zones",
        "dungeons": "Dungeons and raids",
        "creatures": "Creatures",
        "items": "Items",
        "quests": "Quests",
        "professions": "Professions",
        "pvp": "PvP",
        "news": "News",
        "classes": "Classes",
        "races": "Races",
        "guides": "Guides",
        "glossary": "Glossary",
    },
}

CAT_NAMES = {
    "fr": {"zone": "zones", "instance": "instances", "creature": "cr\u00e9atures", "npc": "PNJ", "item": "objets", "quest": "qu\u00eates"},
    "en": {"zone": "zones", "instance": "instances", "creature": "creatures", "npc": "NPCs", "item": "items", "quest": "quests"},
}

TOOLS = {
    "fr": [
        ("../fr/guides/atlas-mondial/", "Atlas mondial"),
        ("../fr/guides/simulateur-de-talents/", "Simulateur de talents"),
        ("../fr/guides/generateur-de-leveling/", "G\u00e9n\u00e9rateur de leveling"),
    ],
    "en": [
        ("../en/guides/world-atlas/", "World atlas"),
        ("../en/guides/talent-builder/", "Talent builder"),
        ("../en/guides/leveling-builder/", "Leveling builder"),
    ],
}


def page_count(lang, folder):
    return len(list((WIKI / lang / folder).glob("*/index.html")))


def load_catalog():
    data = json.loads((WIKI / "assets/search/catalog-v49.json").read_text(encoding="utf-8"))
    return {"total": data.get("total"), "counts": data.get("counts") or {}, "origins": data.get("origins") or {}}


def fmt_num(n, lang):
    s = f"{n:,}"
    return s.replace(",", "\u00a0") if lang == "fr" else s


def parse_sources(html):
    out = []
    for m in re.finditer(
        r'<li id="source-\d+">[\s\S]*?<a href="(https?://[^"]+)"[^>]*>([^<]+)</a>[\s\S]*?(?:publi(?:&eacute;|\u00e9|e) le <time datetime="([^"]+)">([^<]+)</time>)?',
        html,
        re.I,
    ):
        href, label, dt, dlab = m.group(1), m.group(2).strip(), m.group(3), m.group(4)
        item = {"href": href, "label": label}
        if dt:
            item["date"] = dt
            item["date_label"] = dlab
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
    if len(text) > 220:
        text = text[:217].rsplit(" ", 1)[0] + "\u2026"
    return text


def article_meta(path):
    html = path.read_text(encoding="utf-8")
    title_m = re.search(r'<h1[^>]*id="page-title"[^>]*>([^<]+)', html) or re.search(r"<title>([^<]+)", html)
    title = title_m.group(1).replace(" \u2014 Wowkipedia", "").replace(" — Wowkipedia", "").strip() if title_m else path.parent.name
    kicker_m = re.search(r'v2-kicker">([^<]+)', html)
    kicker = kicker_m.group(1).strip() if kicker_m else ""
    times = re.findall(r'<time datetime="([^"]+)">([^<]+)</time>', html)
    date, date_label = (times[0] if times else ("", ""))
    return {
        "title": title,
        "kicker": kicker,
        "date": date,
        "date_label": date_label,
        "summary": first_p(html),
        "sources": parse_sources(html)[:2],
    }


def news_index_entries(lang):
    """Read the public news index (lead + cards) — same order as /actualites/ or /news/."""
    folder = "actualites" if lang == "fr" else "news"
    path = WIKI / lang / folder / "index.html"
    html = path.read_text(encoding="utf-8")
    entries = []
    lead = re.search(
        r'<article class="v2-lead"[\s\S]*?<a class="v2-lead-img" href="([^"]+)"[\s\S]*?<h2[^>]*>([^<]+)[\s\S]*?<p>([\s\S]*?)</p>',
        html,
    )
    if lead:
        href, title, summary = lead.group(1), lead.group(2).strip(), re.sub(r"<[^>]+>", "", lead.group(3))
        summary = re.sub(r"\s+", " ", summary).strip()
        entries.append({"href": href, "title": title, "summary": summary, "date": "", "date_label": ""})
    for m in re.finditer(
        r'<a class="v2-card" href="([^"]+)"[\s\S]*?<strong>([^<]+)</strong>[\s\S]*?<span class="v2-card-text">([\s\S]*?)</span>[\s\S]*?datetime="([^"]+)">([^<]+)',
        html,
    ):
        href, title, summary, dt, dlab = m.groups()
        summary = re.sub(r"<[^>]+>", "", summary)
        summary = re.sub(r"\s+", " ", summary).strip()
        entries.append({"href": href, "title": title, "summary": summary, "date": dt, "date_label": dlab})
    # dedupe by slug, keep first occurrence (lead wins)
    seen = set()
    out = []
    for e in entries:
        slug = e["href"].rstrip("/").split("/")[-1]
        if slug in seen:
            continue
        seen.add(slug)
        out.append(e)
    return out


def article_display_date(html):
    """Prefer a clearly labeled date on the article: event, then published, then updated."""
    patterns = [
        r'<dt>Date de l.{0,20}nement</dt>\s*<dd><time datetime="([^"]+)">([^<]+)',
        r'<dt>Event date</dt>\s*<dd><time datetime="([^"]+)">([^<]+)',
        r'Publi(?:&eacute;|\u00e9|e) le <time datetime="([^"]+)">([^<]+)',
        r'(?:published|publi(?:&eacute;|\u00e9|e)e?) <time datetime="([^"]+)">([^<]+)',
        r'<dt>Mis \u00e0 jour</dt>\s*<dd><time datetime="([^"]+)">([^<]+)',
        r'<dt>Updated</dt>\s*<dd><time datetime="([^"]+)">([^<]+)',
    ]
    for pat in patterns:
        m = re.search(pat, html, re.I)
        if m:
            return m.group(1), m.group(2)
    times = re.findall(r'<time datetime="([^"]+)">([^<]+)</time>', html)
    return (times[0] if times else ("", ""))


def collect_news(lang):
    folder = "actualites" if lang == "fr" else "news"
    prefix = f"../{lang}/{folder}/"
    items = []
    for entry in news_index_entries(lang)[:6]:
        slug = entry["href"].rstrip("/").split("/")[-1]
        art = WIKI / lang / folder / slug / "index.html"
        meta = article_meta(art) if art.exists() else {
            "title": entry["title"], "kicker": "", "date": "", "date_label": "", "summary": "", "sources": []
        }
        # Prefer the public index date when the index listed one; otherwise the article label.
        if entry.get("date"):
            meta["date"] = entry["date"]
            meta["date_label"] = entry["date_label"]
        elif art.exists():
            d, lab = article_display_date(art.read_text(encoding="utf-8"))
            if d:
                meta["date"], meta["date_label"] = d, lab
        if not meta.get("summary") and entry.get("summary"):
            meta["summary"] = entry["summary"]
        # Keep the index title when present (same public wording).
        if entry.get("title"):
            meta["title"] = entry["title"]
        meta["href"] = prefix + slug + "/"
        meta["slug"] = slug
        items.append(meta)
    return items[:5]


def collect_portal_rows(index_html, section_id, limit=6):
    i = index_html.find(f'id="{section_id}"')
    if i < 0:
        return []
    chunk = index_html[i : i + 20000]
    rows = []
    for m in re.finditer(
        r'href="([^"]+)"[\s\S]*?wk-portal-cat">([^<]+)[\s\S]*?wk-portal-title">([^<]+)[\s\S]*?(?:wk-portal-summary">([^<]*))?[\s\S]*?datetime="([^"]+)">([^<]+)',
        chunk,
    ):
        href, cat, title, summary, dt, dlab = m.groups()
        rows.append({
            "href": href,
            "category": cat,
            "title": title,
            "summary": (summary or "").strip(),
            "date": dt,
            "date_label": dlab,
        })
        if len(rows) >= limit:
            break
    return rows


def cat_class(label):
    low = (label or "").lower()
    if any(w in low for w in ("correctif", "hotfix", "patch", "\u00e9quilibrage", "tuning")):
        return "is-update"
    if any(w in low for w in ("guide", "d\u00e9buter", "getting started")):
        return "is-guide"
    return "is-news"


def i18n(lang):
    if lang == "en":
        return {
            "kicker": "Dashboard",
            "published": "Published sheets",
            "catalog": "Search catalog",
            "catalog_note": "Published sheets are wiki pages. Catalog totals count search entries, which is not the same census.",
            "categories": "Explore the encyclopedia",
            "news": "Latest news",
            "all_news": "All news",
            "tools": "Player tools",
            "updates": "Recent encyclopedia updates",
            "updated_on": "Updated",
            "guides": "Recent guides",
            "all_guides": "All guides",
            "account": "My space",
            "account_anon": "You are not signed in. The existing Discord login is offered. No profile is invented.",
            "sign_in": "Sign in with Discord",
            "account_page": "My account",
            "community": "Community",
            "forums": "Forums",
            "forum_fav": "Topic follows and favorites live on the forum, after you sign in.",
            "discord": "Official Discord (WoW Portal Room)",
            "podcast": "Official WoW: Forever podcast",
            "quick": "Quick links",
            "encyclopedia": "Encyclopedia",
            "wiki_az": "All wiki pages A\u2013Z",
            "armory": "Armory (not available)",
            "search_ph": "Search a zone, an item, an NPC, a quest\u2026",
            "search_fallback": "Search the wiki",
            "density": "Display density (saved on this device)",
            "customize": "Customize widgets",
            "customize_help": "Hide or show modules. The choice stays on this device. Nothing is sent to a server.",
            "source": "Source",
            "sources_on": "Original source date",
        }
    return {
        "kicker": "Tableau de bord",
        "published": "Fiches publi\u00e9es",
        "catalog": "Catalogue de recherche",
        "catalog_note": "Les fiches publi\u00e9es sont des pages du wiki. Les totaux catalogue comptent les entr\u00e9es de recherche : ce n\u2019est pas le m\u00eame d\u00e9nombrement.",
        "categories": "Explorer l\u2019encyclop\u00e9die",
        "news": "Derni\u00e8res actualit\u00e9s",
        "all_news": "Toutes les actualit\u00e9s",
        "tools": "Outils du joueur",
        "updates": "Derni\u00e8res mises \u00e0 jour de l\u2019encyclop\u00e9die",
        "updated_on": "Mis \u00e0 jour le",
        "guides": "Guides r\u00e9cemment publi\u00e9s",
        "all_guides": "Tous les guides",
        "account": "Mon espace",
        "account_anon": "Visiteur anonyme : la connexion Discord existante est propos\u00e9e. Aucun profil n\u2019est invent\u00e9.",
        "sign_in": "Se connecter avec Discord",
        "account_page": "Mon compte",
        "community": "Communaut\u00e9",
        "forums": "Forums",
        "forum_fav": "Les suivis et favoris de discussions sont sur le forum, apr\u00e8s connexion.",
        "discord": "Discord officiel (WoW Portal Room)",
        "podcast": "Podcast officiel WoW: Forever",
        "quick": "Acc\u00e8s rapides",
        "encyclopedia": "Encyclop\u00e9die",
        "wiki_az": "Tout le wiki de A \u00e0 Z",
        "armory": "Armurerie (non disponible)",
        "search_ph": "Rechercher une zone, un objet, un PNJ, une qu\u00eate\u2026",
        "search_fallback": "Rechercher dans le wiki",
        "density": "Mode d\u2019affichage (m\u00e9moris\u00e9 sur cet appareil)",
        "customize": "Personnaliser les modules",
        "customize_help": "Masquer ou afficher les modules. Le choix reste sur cet appareil. Rien n\u2019est envoy\u00e9 \u00e0 un serveur.",
        "source": "Source",
        "sources_on": "Date originale de la source",
    }


def render_tiles(lang, prefix, catalog, t):
    counts = catalog["counts"]
    bits = []
    for sid, icon, fr_f, en_f, _fr_l, _en_l, cat_keys in SECTIONS:
        folder = fr_f if lang == "fr" else en_f
        label = SECTION_LABELS[lang][sid]
        href = f"{prefix}{lang}/{folder}/"
        published = page_count(lang, folder)
        pub_short = "Fiches" if lang == "fr" else "Sheets"
        count_html = [
            f'<span data-short="{escape(pub_short)}">{escape(t["published"])} <strong>{fmt_num(published, lang)}</strong></span>'
        ]
        for key, _a, _b in cat_keys:
            n = counts.get(key)
            if n is None:
                continue
            name = CAT_NAMES[lang][key]
            cat_short = ("Catalogue \u00b7 " if lang == "fr" else "Catalog \u00b7 ") + name
            count_html.append(
                f'<span data-short="{escape(cat_short)}">{escape(t["catalog"])} ({escape(name)}) <strong>{fmt_num(n, lang)}</strong></span>'
            )
        bits.append(
            f'<a class="wk-ds-tile" href="{escape(href)}">{ICONS[icon]}'
            f'<span class="wk-ds-tile-name">{escape(label)}</span>'
            f'<span class="wk-ds-tile-counts">{"".join(count_html)}</span></a>'
        )
    return '<div class="wk-ds-catgrid">' + "".join(bits) + "</div>"


def render_news(items, t):
    rows = []
    for it in items:
        cat = it.get("kicker") or t["news"]
        meta = []
        if it.get("date"):
            meta.append(f'<time datetime="{escape(it["date"])}">{escape(it["date_label"] or it["date"])}</time>')
        for src in it.get("sources") or []:
            label = src["label"]
            try:
                host = urlparse(src["href"]).netloc or label
            except Exception:
                host = label
            line = (
                f'<a href="{escape(src["href"])}" rel="noopener noreferrer" '
                f'title="{escape(label)}">{escape(host)}</a>'
            )
            if src.get("date"):
                line += (
                    f' <span class="wk-ds-meta-date">({escape(t["sources_on"])} '
                    f'<time datetime="{escape(src["date"])}">{escape(src.get("date_label") or src["date"])}</time>)</span>'
                )
            meta.append(line)
        summary = f'<p>{escape(it["summary"])}</p>' if it.get("summary") else ""
        rows.append(
            '<article class="wk-ds-news">'
            f'<span class="wk-ds-cat {cat_class(cat)}">{escape(cat)}</span>'
            f'<div class="wk-ds-meta">{"".join(meta)}</div>'
            f'<div class="wk-ds-news-content">'
            f'<a class="wk-ds-news-title" href="{escape(it["href"])}">{escape(it["title"])}</a>'
            f"{summary}</div></article>"
        )
    return "".join(rows)


def render_updates(rows, t):
    if not rows:
        return ""
    items = []
    for r in rows:
        items.append(
            '<article class="wk-ds-news">'
            f'<span class="wk-ds-cat">{escape(r["category"])}</span>'
            f'<div class="wk-ds-meta"><time datetime="{escape(r["date"])}">{escape(t["updated_on"])} {escape(r["date_label"])}</time></div>'
            f'<div class="wk-ds-news-content">'
            f'<a class="wk-ds-news-title" href="{escape(r["href"])}">{escape(r["title"])}</a>'
            + (f'<p>{escape(r["summary"])}</p>' if r.get("summary") else "")
            + "</div></article>"
        )
    return "".join(items)


def original_home_html(rel_path):
    """Portal 'recent updates' and guides lists as last committed before this rewrite."""
    import subprocess
    rel = str(rel_path)
    try:
        raw = subprocess.check_output(["git", "show", f"3e177942097c9cde68d9fa72573fd205af208ea7:{rel}"], cwd=str(ROOT))
        return raw.decode("utf-8")
    except Exception:
        return (ROOT / rel_path).read_text(encoding="utf-8")


def render_main(lang, prefix, catalog, current):
    t = i18n(lang)
    news = collect_news(lang)
    # Prefer the committed pre-dashboard portal lists (re-runnable).
    if lang == "en":
        seed = original_home_html("wiki/en/index.html")
    else:
        seed = original_home_html("wiki/fr/index.html")
    updates = collect_portal_rows(seed, "portal-updated-title", 6)
    guides = collect_portal_rows(seed, "portal-guides-title", 6)
    tiles = render_tiles(lang, prefix, catalog, t)
    h1 = re.search(r'<h1 id="hero-title"[^>]*>([^<]+)', current)
    h1_text = h1.group(1) if h1 else (
        "Fiches, guides et actualit\u00e9s de World of Warcraft: Forever, v\u00e9rifi\u00e9s et sourc\u00e9s."
        if lang == "fr"
        else "Sheets, guides and news for World of Warcraft: Forever, checked and sourced."
    )
    ency = f"{prefix}{lang}/{'encyclopedie' if lang == 'fr' else 'encyclopedia'}/"
    news_idx = f"{prefix}{lang}/{'actualites' if lang == 'fr' else 'news'}/"
    guides_idx = f"{prefix}{lang}/guides/"
    wiki_az = f"{prefix}{lang}/wiki/"
    discord = (
        f"{prefix}fr/actualites/le-discord-officiel-wow-portal-room-accueille-les-joueurs-forever/"
        if lang == "fr"
        else f"{prefix}en/news/official-wow-portal-room-discord-welcomes-forever-players/"
    )
    podcast = (
        f"{prefix}fr/actualites/le-podcast-officiel-wow-forever/"
        if lang == "fr"
        else f"{prefix}en/news/the-official-wow-forever-podcast/"
    )
    tools = "".join(
        f'<a class="wk-ds-action" href="{escape(href)}">{escape(label)}</a>'
        for href, label in TOOLS[lang]
    )
    if prefix == "./":
        tools = tools.replace('href="../', 'href="./')

    guide_rows = []
    for g in guides:
        href = g["href"]
        if prefix == "./" and href.startswith("../"):
            href = href.replace("../", "./", 1)
        guide_rows.append(
            "<li><a href=\"" + escape(href) + "\">" + escape(g["title"])
            + "</a> <span class=\"wk-ds-meta\"><time datetime=\"" + escape(g["date"]) + "\">"
            + escape(g["date_label"]) + "</time></span></li>"
        )

    def fix_hrefs(html):
        if prefix == "./":
            return html.replace('href="../', 'href="./')
        return html

    news_html = fix_hrefs(render_news(news, t))
    updates_html = fix_hrefs(render_updates(updates, t))
    tiles = fix_hrefs(tiles)
    rarr = "&#8594;"

    metiers_label = "M\u00e9tiers" if lang == "fr" else "Professions"
    news_label = t["all_news"] if lang == "en" else "Actualit\u00e9s"
    guides_label = t["all_guides"] if lang == "en" else "Guides"
    quick = [
        (ency, t["encyclopedia"]),
        (news_idx, news_label),
        (guides_idx, guides_label),
        (f"{prefix}{lang}/zones/", "Zones"),
        (f"{prefix}{lang}/{'metiers' if lang == 'fr' else 'professions'}/", metiers_label),
        (wiki_az, t["wiki_az"]),
        ("/community/", t["forums"]),
        ("/account/", t["account_page"]),
    ]
    for href, label in TOOLS[lang]:
        if prefix == "./":
            href = href.replace("../", "./", 1)
        quick.append((href, label))

    quick_html = "".join(f'<a class="wk-ds-action" href="{escape(h)}">{escape(l)}</a>' for h, l in quick)
    quick_html += f'<button class="wk-ds-action" type="button" disabled aria-disabled="true">{escape(t["armory"])}</button>'

    density = (
        f'<fieldset class="wk-ds-density" data-wk-density-switch>'
        f'<legend>{escape(t["density"])}</legend>'
        f'<label><input type="radio" name="wk-density" data-wk-density-value="ultra" value="ultra"> Ultra-compact</label>'
        f'<label><input type="radio" name="wk-density" data-wk-density-value="compact" value="compact"> Compact</label>'
        f'<label class="is-current"><input type="radio" name="wk-density" data-wk-density-value="confort" value="confort" checked> Confort</label>'
        f'<label><input type="radio" name="wk-density" data-wk-density-value="tv" value="tv"> TV</label>'
        f"</fieldset>"
    )

    return (
        f'<main id="main-content" class="wk-ds-shell wk-home-dash" data-wk-density="confort" tabindex="-1">\n'
        f'<header class="wk-ds-box wk-home-dash-head">\n'
        f'<p class="wk-ds-meta">{escape(t["kicker"])}</p>\n'
        f'<h1 id="hero-title" class="wk-home-line">{escape(h1_text)}</h1>\n'
        f'<div class="wk-home-search" id="wk-home-search" data-wk-search-mount>'
        f'<a class="v39-hero-search" href="{escape(wiki_az)}" data-v39-search>'
        f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>'
        f'<span>{escape(t["search_ph"])}</span></a>'
        f'<p class="wk-home-search-fallback"><a href="{escape(wiki_az)}">{escape(t["search_fallback"])}</a></p></div>\n'
        f"{density}\n"
        f"</header>\n"
        f'<div class="wk-ds-dashboard" data-wk-dashboard>\n'
        f'<div class="wk-ds-column" data-wk-dash-col="left">\n'
        f'<section class="wk-ds-box" data-wk-widget="categories" aria-labelledby="explore-title">\n'
        f'<h2 class="wk-ds-box-title" id="explore-title">{escape(t["categories"])}</h2>\n'
        f'<p class="wk-ds-note">{escape(t["catalog_note"])}</p>\n'
        f"{tiles}\n"
        f"</section>\n"
        f'<section class="wk-ds-box" data-wk-widget="community" aria-labelledby="community-title">\n'
        f'<h2 class="wk-ds-box-title" id="community-title">{escape(t["community"])}</h2>\n'
        f'<p class="wk-ds-note">{escape(t["forum_fav"])}</p>\n'
        f'<nav class="wk-ds-quick" aria-label="{escape(t["community"])}">\n'
        f'<a class="wk-ds-action" href="/community/">{escape(t["forums"])}</a>\n'
        f'<a class="wk-ds-action" href="{escape(discord)}">{escape(t["discord"])}</a>\n'
        f'<a class="wk-ds-action" href="{escape(podcast)}">{escape(t["podcast"])}</a>\n'
        f"</nav>\n"
        f"</section>\n"
        f"</div>\n"
        f'<div class="wk-ds-column" data-wk-dash-col="center">\n'
        f'<section class="wk-ds-box" data-wk-widget="news" aria-labelledby="portal-news-title">\n'
        f'<h2 class="wk-ds-box-title" id="portal-news-title">{escape(t["news"])}</h2>\n'
        f'<p class="wk-ds-note"><a href="{escape(news_idx)}">{escape(t["all_news"])} <span aria-hidden="true">{rarr}</span></a></p>\n'
        f"{news_html}\n"
        f"</section>\n"
        f'<section class="wk-ds-box" data-wk-widget="tools" aria-labelledby="tools-title">\n'
        f'<h2 class="wk-ds-box-title" id="tools-title">{escape(t["tools"])}</h2>\n'
        f'<nav class="wk-ds-quick" aria-label="{escape(t["tools"])}">{tools}</nav>\n'
        f"</section>\n"
        f'<section class="wk-ds-box" data-wk-widget="updates" aria-labelledby="portal-updated-title">\n'
        f'<h2 class="wk-ds-box-title" id="portal-updated-title">{escape(t["updates"])}</h2>\n'
        f"{updates_html}\n"
        f"</section>\n"
        f"</div>\n"
        f'<div class="wk-ds-column" data-wk-dash-col="right">\n'
        f'<section class="wk-ds-box" data-wk-widget="account" aria-labelledby="account-title">\n'
        f'<h2 class="wk-ds-box-title" id="account-title">{escape(t["account"])}</h2>\n'
        f'<p class="wk-ds-note">{escape(t["account_anon"])}</p>\n'
        f'<p class="wk-ds-quick"><a class="wk-ds-action is-primary" href="/account/">{escape(t["sign_in"])}</a>\n'
        f'<a class="wk-ds-action" href="/account/">{escape(t["account_page"])}</a></p>\n'
        f"</section>\n"
        f'<section class="wk-ds-box" data-wk-widget="guides" aria-labelledby="portal-guides-title">\n'
        f'<h2 class="wk-ds-box-title" id="portal-guides-title">{escape(t["guides"])}</h2>\n'
        f'<p class="wk-ds-note"><a href="{escape(guides_idx)}">{escape(t["all_guides"])} <span aria-hidden="true">{rarr}</span></a></p>\n'
        f'<ul class="wk-dash-list">{"".join(guide_rows)}</ul>\n'
        f"</section>\n"
        f'<details class="wk-ds-box wk-dash-customize" data-wk-widget="customize">\n'
        f'<summary class="wk-ds-box-title">{escape(t["customize"])}</summary>\n'
        f'<p class="wk-ds-note">{escape(t["customize_help"])}</p>\n'
        f'<div data-wk-widget-registry></div>\n'
        f"</details>\n"
        f"</div>\n"
        f"</div>\n"
        f'<section class="wk-ds-box" data-wk-widget="quicklinks" aria-labelledby="quick-title">\n'
        f'<h2 class="wk-ds-box-title" id="quick-title">{escape(t["quick"])}</h2>\n'
        f'<nav class="wk-ds-quick" aria-label="{escape(t["quick"])}">{quick_html}</nav>\n'
        f"</section>\n"
        f"</main>"
    )


def extract_seo(raw):
    return {
        "title": re.search(r"<title>([^<]+)", raw).group(1),
        "description": re.search(r'name="description" content="([^"]*)"', raw).group(1),
        "canonical": re.search(r'rel="canonical" href="([^"]+)"', raw).group(1),
        "hreflang": re.findall(r'rel="alternate" hreflang="([^"]+)" href="([^"]+)"', raw),
    }


def patch_index(path, lang, prefix, catalog):
    raw = path.read_text(encoding="utf-8")
    seo = extract_seo(raw)
    start = raw.find("<main")
    end = raw.find("</main>")
    if start < 0 or end < 0:
        raise SystemExit(f"main not found in {path}")
    end = end + len("</main>")
    css_href = f"{prefix}wk-dashboard.css?v={TOKEN}"
    raw = __import__("re").sub(r"wk-dashboard\.css\?v=[^"]+", f"wk-dashboard.css?v={TOKEN}", raw)
    if css_href not in raw:
        needle = f'<link rel="stylesheet" href="{prefix}wk-design.css?v=491e08">'
        if needle not in raw:
            raise SystemExit(f"wk-design.css link not found in {path}")
        raw = raw.replace(needle, needle + "\n" + f'<link rel="stylesheet" href="{css_href}">', 1)
    scripts = (
        f'<script src="{prefix}wk-density.js?v={TOKEN}"></script>'
        f'<script src="{prefix}wk-dashboard.js?v={TOKEN}"></script>'
        f'<script type="module" src="{prefix}wk-header.js?v=491e08"></script>'
    )
    raw = re.sub(
        r'(?:<script src="[^"]*wk-density\.js[^"]*"></script>)?(?:<script src="[^"]*wk-dashboard\.js[^"]*"></script>)?<script type="module" src="[^"]*wk-header\.js[^"]*"></script>',
        scripts,
        raw,
        count=1,
    )
    start = raw.find("<main")
    end = raw.find("</main>") + len("</main>")
    main = render_main(lang, prefix, catalog, raw)
    new = raw[:start] + main + raw[end:]
    assert f'<title>{seo["title"]}</title>' in new, "title changed"
    assert f'content="{seo["description"]}"' in new, "description changed"
    assert f'href="{seo["canonical"]}"' in new, "canonical changed"
    for hl, href in seo["hreflang"]:
        assert f'hreflang="{hl}" href="{href}"' in new, f"hreflang {hl} changed"
    path.write_text(new, encoding="utf-8")
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "seo": {k: seo[k] for k in ("title", "description", "canonical")}}


def main():
    catalog = load_catalog()
    news_fr = collect_news("fr")
    news_en = collect_news("en")
    payload = {
        "token": TOKEN,
        "catalog_total": catalog["total"],
        "catalog_counts": catalog["counts"],
        "published": {
            lang: {
                (fr if lang == "fr" else en): page_count(lang, fr if lang == "fr" else en)
                for _, _, fr, en, _, _, _ in SECTIONS
            }
            for lang in ("fr", "en")
        },
        "news_fr": news_fr,
        "news_en": news_en,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    results = [
        patch_index(WIKI / "fr/index.html", "fr", "../", catalog),
        patch_index(WIKI / "en/index.html", "en", "../", catalog),
        patch_index(WIKI / "index.html", "fr", "./", catalog),
    ]
    print(json.dumps({"json": str(OUT_JSON.relative_to(ROOT)), "pages": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
