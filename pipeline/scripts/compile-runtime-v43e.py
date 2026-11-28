#!/usr/bin/env python3
"""Compile pipeline/data/entries-runtime-v43e.json from the v42 snapshot + published v43e pages.

Updates Correctifs Forever, Abonnement, Podcast (ép. 8) and adds the Blackmaw Hold
news article, using only the local v43e wiki package (no invented facts).
Does not run import.mjs, does not regenerate or deploy the wiki.
"""
from __future__ import annotations

import html
import json
import re
import sys
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = DATA / "entries-runtime-v42.json"
OUT = DATA / "entries-runtime-v43e.json"
LOTS = DATA / "lots" / "v43e"
DEFAULT_WIKI = Path("/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki")
ACTOR = "Koa"
NOW = "2026-11-28T21:05:00.000Z"
NOTE = (
    "Réintégration pipeline (t433u) : mises à jour d’articles v43c–v43e déjà publiées en ligne. "
    "Pas une nouvelle publication ni un déploiement."
)
GV = "World of Warcraft: Forever — annonces officielles, état documentaire 2026-11-28"
LICENSE = (
    "Droits réservés Blizzard ; référence et synthèse originale, "
    "réutilisation à vérifier lors de la revue humaine."
)

PAGES = {
    "forever-news-hotfixes-nov5-6": {
        "fr": "fr/actualites/correctifs-forever-5-et-6-novembre",
        "en": "en/news/forever-hotfixes-november-5-6",
        "kind": "revise",
    },
    "forever-news-access": {
        "fr": "fr/actualites/abonnement-et-acces-au-jeu",
        "en": "en/news/subscription-and-game-access",
        "kind": "revise",
    },
    "forever-news-podcast-series": {
        "fr": "fr/actualites/le-podcast-officiel-wow-forever",
        "en": "en/news/the-official-wow-forever-podcast",
        "kind": "revise",
    },
    "article-blackmaw-hold-abuse-actions": {
        "fr": "fr/actualites/sanctions-abus-blackmaw-hold",
        "en": "en/news/blackmaw-hold-abuse-actions",
        "kind": "new",
        "slug": {"fr": "sanctions-abus-blackmaw-hold", "en": "blackmaw-hold-abuse-actions"},
        "category": "news",
        "subcategory": "annonces",
        "relations": ["forever-dungeon-blackmaw-hold"],
    },
}

SKIP_SECTIONS = {"sources", "discussion", "et-maintenant"}
LEAD_IDS = {"introduction", "en-bref"}
KEY_IDS = {"a-retenir"}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def inner_text(fragment: str, keep_cites: bool = False) -> str:
    if not keep_cites:
        fragment = re.sub(r"<sup class=\"cite\">.*?</sup>", "", fragment, flags=re.S)
    fragment = re.sub(r"<span class=\"status-pill[^\"]*\">.*?</span>", "", fragment, flags=re.S)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return normalize(fragment)


def cites(fragment: str) -> list[int]:
    found = [int(n) for n in re.findall(r'href="#source-(\d+)"', fragment)]
    return list(dict.fromkeys(found))


def section_inner(page: str, section_id: str) -> str | None:
    match = re.search(
        rf'<section\b[^>]*\sid="{re.escape(section_id)}"[^>]*>(.*?)</section>',
        page,
        re.S,
    )
    return match.group(1) if match else None


def heading(inner: str) -> str:
    match = re.search(r"<h2[^>]*>(.*?)</h2>", inner, re.S)
    return inner_text(match.group(1)) if match else ""


def iter_blocks(inner: str):
    """Yield content blocks after the section h2 (and skip h3 used as labels later)."""
    inner = re.sub(r"^.*?</h2>", "", inner, count=1, flags=re.S)
    for match in re.finditer(r"<(p|ul|ol)\b([^>]*)>(.*?)</\1>", inner, re.S):
        tag, attrs, body = match.group(1), match.group(2), match.group(3)
        cls = re.search(r'class="([^"]+)"', attrs)
        if tag == "p" and cls and "panel-note" in cls.group(1):
            continue
        if tag == "p":
            text = inner_text(body)
            if text:
                yield {"type": "p", "text": text, "src": cites(body)}
        else:
            items = []
            for item in re.finditer(r"<li\b[^>]*>(.*?)</li>", body, re.S):
                text = inner_text(item.group(1))
                if text:
                    items.append({"text": text, "src": cites(item.group(1))})
            if items:
                yield {"type": "list", "items": items}


def parse_sources(page: str) -> list[dict]:
    inner = section_inner(page, "sources") or ""
    out = []
    for item in re.finditer(r'<li\b[^>]*id="source-(\d+)"[^>]*>(.*?)</li>', inner, re.S):
        n, body = int(item.group(1)), item.group(2)
        link = re.search(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', body, re.S)
        lang = re.search(r'hreflang="([^"]+)"', body)
        lang = (lang.group(1) if lang else "") or ""
        if not lang:
            flagged = re.search(r'class="source-lang">\(\s*([A-Z]{2})\s*\)</span>', body)
            lang = flagged.group(1).lower() if flagged else ""
        published = re.search(
            r"(?:publi[ée]\w*\s+le|published(?:\s+on)?)\s*<time datetime=\"([^\"]+)\"",
            body,
            re.I,
        )
        accessed_m = re.search(
            r"(?:consult[ée]\w*(?:\s+le)?|accessed(?:\s+on)?)\s*<time datetime=\"([^\"]+)\"",
            body,
            re.I,
        )
        times = re.findall(r'<time datetime="([^"]+)"', body)
        published_at = published.group(1) if published else None
        accessed = accessed_m.group(1) if accessed_m else (times[1] if len(times) > 1 else None)
        if not link:
            continue
        out.append({
            "n": n,
            "url": html.unescape(link.group(1)),
            "title": inner_text(link.group(2)),
            "language": lang or None,
            "publishedAt": published_at,
            "accessedAt": accessed,
        })
    return out


def parse_status_grid(page: str, lang: str) -> dict:
    inner = section_inner(page, "et-maintenant") or ""
    result = {"dates": [], "confirmed": [], "pending": []}
    # Dates
    for item in re.finditer(r"<ol class=\"timeline\">(.*?)</ol>", inner, re.S):
        for li in re.finditer(r"<li\b[^>]*>(.*?)</li>", item.group(1), re.S):
            body = li.group(1)
            date = re.search(r'<time datetime="([^"]+)"', body)
            text = inner_text(re.sub(r"<time[^>]*>.*?</time>", "", body, flags=re.S))
            if not text:
                continue
            rec = {lang: text, "src": cites(body)}
            if date:
                rec["date"] = date.group(1)
            result["dates"].append(rec)
    # Confirmed / pending: first ul after the matching h3
    for kind, patterns in (
        ("confirmed", (r"Confirmé par les sources officielles", r"Confirmed by official sources")),
        ("pending", (r"Reste à confirmer", r"Still to be confirmed", r"To be confirmed")),
    ):
        match = None
        for pat in patterns:
            match = re.search(rf"<h3>\s*{pat}\s*</h3>\s*<ul>(.*?)</ul>", inner, re.S)
            if match:
                break
        if not match:
            continue
        for li in re.finditer(r"<li\b[^>]*>(.*?)</li>", match.group(1), re.S):
            text = inner_text(li.group(1))
            if text:
                rec = {lang: text, "src": cites(li.group(1))}
                result[kind].append(rec)
    return result


def parse_page(path: Path, lang: str) -> dict:
    page = path.read_text(encoding="utf-8")
    title_m = re.search(r'id="page-title"[^>]*>(.*?)</h1>', page, re.S)
    data = {
        "title": inner_text(title_m.group(1)) if title_m else "",
        "lead": "",
        "keyPoints": [],
        "sections": [],
        "sources": parse_sources(page),
        "dates": [],
        "confirmed": [],
        "pending": [],
    }
    for match in re.finditer(r'<section\b([^>]*)>(.*?)</section>', page, re.S):
        attrs, inner = match.group(1), match.group(2)
        sid = re.search(r'id="([^"]+)"', attrs)
        if not sid:
            continue
        sid = sid.group(1)
        if sid in SKIP_SECTIONS:
            if sid == "et-maintenant":
                grid = parse_status_grid(page, lang)
                data["dates"], data["confirmed"], data["pending"] = grid["dates"], grid["confirmed"], grid["pending"]
            continue
        if sid in LEAD_IDS:
            for block in iter_blocks(inner):
                if block["type"] == "p" and not data["lead"]:
                    data["lead"] = block
                    break
            continue
        if sid in KEY_IDS:
            for block in iter_blocks(inner):
                if block["type"] == "list":
                    data["keyPoints"] = block["items"]
            continue
        blocks = list(iter_blocks(inner))
        cls = re.search(r'class="([^"]+)"', attrs)
        is_analysis = bool(cls and "is-analysis" in cls.group(1))
        if is_analysis:
            converted = []
            for block in blocks:
                if block["type"] == "p":
                    converted.append({"type": "analysis", "text": block["text"], "src": block["src"]})
                else:
                    converted.append(block)
            blocks = converted
        data["sections"].append({"id": sid, "title": heading(inner), "blocks": blocks})
    return data


def source_fingerprint(url: str) -> tuple:
    """Exact citation identity: article slug and forum post number are significant."""
    parsed = urlparse(url)
    path = parsed.path.rstrip("/")
    article = re.search(r"/article/(\d+)(?:/([^/?#]+))?", path)
    if article:
        loc = path
        lang = "fr" if "/fr-fr/" in loc else "en" if "/en-us/" in loc else ""
        return ("article", article.group(1), lang, article.group(2) or "")
    # /t/ID, /t/ID/POST, or /t/slug/ID[/POST]
    if "/t/" in path:
        parts = path.split("/t/", 1)[1].split("/")
        if parts and parts[0].isdigit():
            topic_id, post = parts[0], parts[1] if len(parts) > 1 else ""
        elif len(parts) >= 2 and parts[1].isdigit():
            topic_id, post = parts[1], parts[2] if len(parts) > 2 else ""
        else:
            topic_id, post = "", ""
        if topic_id:
            host = "us" if "us.forums" in parsed.netloc else "eu" if "eu.forums" in parsed.netloc else parsed.netloc
            return ("topic", host, topic_id, post or "")
    return ("url", url.rstrip("/"))


def suggest_key(src: dict) -> str:
    fp = source_fingerprint(src["url"])
    if fp[0] == "article":
        base = f"bz-{fp[1]}-{fp[2] or 'ref'}"
    elif fp[0] == "topic":
        base = f"bz-{fp[1]}-{fp[2]}"
        if fp[3]:
            base = f"{base}-{fp[3]}"
    else:
        base = "bz-src"
    date = (src.get("publishedAt") or src.get("accessedAt") or "").replace("-", "")
    return base, date


def assign_key(src: dict, existing_by_url: dict, existing_by_fp: dict, used: set, emitted_urls: set) -> str:
    url = src["url"]
    fp = source_fingerprint(url)
    # Reuse an existing key only for the first occurrence of that exact URL.
    existing_key = existing_by_url.get(url)
    if url not in emitted_urls and existing_key:
        used.add(existing_key)
        emitted_urls.add(url)
        return existing_key
    if url not in emitted_urls and fp in existing_by_fp:
        key = existing_by_fp[fp]
        used.add(key)
        emitted_urls.add(url)
        return key
    base, date = suggest_key(src)
    key = base
    if key in used and date:
        key = f"{base}-{date}"
    n = 2
    while key in used:
        key = f"{base}-{n}"
        n += 1
    used.add(key)
    emitted_urls.add(url)
    return key


def source_record(piece: dict, key: str, existing_by_key: dict) -> dict:
    prev = existing_by_key.get(key) or {}
    rec = {
        "key": key,
        "language": piece.get("language") or prev.get("language") or "en",
        "url": piece["url"],
        "title": piece["title"],
        "license": prev.get("license") or LICENSE,
        "gameVersion": GV,
    }
    if piece.get("publishedAt"):
        rec["publishedAt"] = piece["publishedAt"]
    elif prev.get("publishedAt"):
        rec["publishedAt"] = prev["publishedAt"]
    if piece.get("accessedAt"):
        rec["accessedAt"] = piece["accessedAt"]
    elif prev.get("accessedAt"):
        rec["accessedAt"] = prev["accessedAt"]
    return rec


def merge_bilingual(fr: dict, en: dict, existing_sources: list) -> dict:
    existing_by_url = {}
    existing_by_fp = {}
    existing_by_key = {}
    used = set()
    for src in existing_sources:
        url = src.get("url")
        key = src.get("key")
        if key:
            existing_by_key[key] = src
            used.add(key)
        if url and key and url not in existing_by_url:
            existing_by_url[url] = key
            existing_by_fp[source_fingerprint(url)] = key
    # URLs without a key (legacy stubs) still get a fingerprint later.
    for src in existing_sources:
        url, key = src.get("url"), src.get("key")
        if url and not key:
            existing_by_url.setdefault(url, None)

    by_n = {}
    for lang, parsed in (("fr", fr), ("en", en)):
        for src in parsed["sources"]:
            by_n.setdefault(src["n"], {})[lang] = src
    sources = []
    src_by_n = {}
    emitted_urls = set()
    emitted_keys_this = set()

    def emit(piece: dict, default_lang: str, n: int) -> None:
        piece = dict(piece)
        piece["language"] = piece.get("language") or default_lang
        key = assign_key(piece, existing_by_url, existing_by_fp, used, emitted_urls)
        rec = source_record(piece, key, existing_by_key)
        sources.append(rec)
        src_by_n.setdefault(n, []).append(key)
        emitted_keys_this.add(key)

    for n in sorted(by_n):
        fr_s, en_s = by_n[n].get("fr"), by_n[n].get("en")
        # When FR and EN list different URLs under the same number, keep both.
        if fr_s and en_s and fr_s["url"] != en_s["url"]:
            emit(en_s, "en", n)
            emit(fr_s, "fr", n)
        else:
            chosen = en_s or fr_s
            emit(chosen, (chosen.get("language") or "en"), n)

    keys_only = [s["key"] for s in sources]
    if len(keys_only) != len(set(keys_only)):
        raise SystemExit(f"duplicate source keys: {keys_only}")
    if any(not k for k in keys_only):
        raise SystemExit("source without key")

    def map_src(nums: list[int]) -> list[str]:
        keys = []
        for n in nums:
            for key in src_by_n.get(n, []):
                if key not in keys:
                    keys.append(key)
        return keys

    def merge_text_item(a: dict, b: dict) -> dict:
        rec = {"fr": a["text"], "en": b["text"]}
        src = map_src((a.get("src") or []) + (b.get("src") or []))
        if src:
            rec["src"] = src
        return rec

    if not fr["lead"] or not en["lead"]:
        raise SystemExit("missing lead in FR or EN")
    lead = merge_text_item(fr["lead"], en["lead"])

    if len(fr["keyPoints"]) != len(en["keyPoints"]):
        raise SystemExit(f"keyPoints length mismatch: {len(fr['keyPoints'])} vs {len(en['keyPoints'])}")
    key_points = [merge_text_item(a, b) for a, b in zip(fr["keyPoints"], en["keyPoints"])]

    if [s["id"] for s in fr["sections"]] != [s["id"] for s in en["sections"]]:
        raise SystemExit(f"section id mismatch: {[s['id'] for s in fr['sections']]} vs {[s['id'] for s in en['sections']]}")

    sections = []
    for fs, es in zip(fr["sections"], en["sections"]):
        if len(fs["blocks"]) != len(es["blocks"]):
            raise SystemExit(f"block count mismatch in {fs['id']}: {len(fs['blocks'])} vs {len(es['blocks'])}")
        blocks = []
        for fb, eb in zip(fs["blocks"], es["blocks"]):
            if fb["type"] != eb["type"]:
                raise SystemExit(f"block type mismatch in {fs['id']}: {fb['type']} vs {eb['type']}")
            if fb["type"] in {"p", "analysis"}:
                rec = {"type": fb["type"], "fr": fb["text"], "en": eb["text"]}
                src = map_src((fb.get("src") or []) + (eb.get("src") or []))
                if src:
                    rec["src"] = src
                if fb["type"] == "analysis":
                    rec["label"] = {"fr": fs["title"], "en": es["title"]}
                blocks.append(rec)
            else:
                if len(fb["items"]) != len(eb["items"]):
                    raise SystemExit(f"list length mismatch in {fs['id']}")
                items = [merge_text_item(a, b) for a, b in zip(fb["items"], eb["items"])]
                blocks.append({"type": "list", "items": items})
        sections.append({"id": fs["id"], "title": {"fr": fs["title"], "en": es["title"]}, "blocks": blocks})

    def merge_status(fr_list, en_list, with_date=False):
        if len(fr_list) != len(en_list):
            raise SystemExit(f"status list length mismatch: {len(fr_list)} vs {len(en_list)}")
        out = []
        for a, b in zip(fr_list, en_list):
            rec = {"fr": a["fr"], "en": b[ "en" if "en" in b else "fr"]}
            # parse_status_grid stores {lang: text}
            rec = {"fr": a.get("fr") or a.get("text"), "en": b.get("en") or b.get("text")}
            src = map_src((a.get("src") or []) + (b.get("src") or []))
            if src:
                rec["src"] = src
            if with_date:
                rec["date"] = a.get("date") or b.get("date")
            out.append(rec)
        return out

    # parse_status_grid already used lang keys
    dates = merge_status(fr["dates"], en["dates"], with_date=True)
    confirmed = merge_status(fr["confirmed"], en["confirmed"])
    pending = merge_status(fr["pending"], en["pending"])

    return {
        "title": {"fr": fr["title"], "en": en["title"]},
        "lead": lead,
        "keyPoints": key_points,
        "sections": sections,
        "dates": dates,
        "confirmed": confirmed,
        "pending": pending,
        "sources": sources,
        "description": {"fr": lead["fr"], "en": lead["en"]},
    }


def append_history(entry: dict, note: str) -> None:
    history = entry.setdefault("history", [])
    if not isinstance(history, list):
        raise SystemExit(f"{entry.get('id')}: history is not a list")
    history.append({"at": NOW, "actor": ACTOR, "note": note, "version": entry.get("version")})


def apply_article(entry: dict, merged: dict, slug: dict) -> dict:
    article = entry.get("article") or {"format": 1, "illustration": "news"}
    article = deepcopy(article)
    article.setdefault("format", 1)
    article.setdefault("illustration", "news")
    article["slug"] = slug
    article["lead"] = merged["lead"]
    if merged["keyPoints"]:
        article["keyPoints"] = merged["keyPoints"]
    elif "keyPoints" in article:
        del article["keyPoints"]
    article["sections"] = merged["sections"]
    if merged["dates"]:
        article["dates"] = merged["dates"]
    if merged["confirmed"]:
        article["confirmed"] = merged["confirmed"]
    if merged["pending"]:
        article["pending"] = merged["pending"]
    entry["article"] = article
    entry["title"] = merged["title"]
    entry["description"] = merged["description"]
    entry["sources"] = merged["sources"]
    entry["updatedAt"] = NOW
    entry["gameVersion"] = GV
    entry["status"] = "published"
    return entry


def main(wiki: Path = DEFAULT_WIKI) -> int:
    records = json.loads(SEED.read_text(encoding="utf-8"))
    by_id = {e["id"]: i for i, e in enumerate(records)}
    new_lot, rev_lot = [], []
    report = {"inserted": [], "revised": []}

    for eid, meta in PAGES.items():
        fr = parse_page(wiki / meta["fr"] / "index.html", "fr")
        en = parse_page(wiki / meta["en"] / "index.html", "en")
        if eid in by_id:
            existing = records[by_id[eid]]
            existing_sources = existing.get("sources") or []
            slug = ((existing.get("article") or {}).get("slug")) or {
                "fr": meta["fr"].rsplit("/", 1)[-1],
                "en": meta["en"].rsplit("/", 1)[-1],
            }
        else:
            existing_sources = []
            slug = meta["slug"]
        merged = merge_bilingual(fr, en, existing_sources)
        if meta["kind"] == "new":
            entry = {
                "id": eid,
                "title": merged["title"],
                "category": meta["category"],
                "subcategory": meta["subcategory"],
                "description": merged["description"],
                "sources": merged["sources"],
                "status": "published",
                "identityConfirmed": True,
                "updatedAt": NOW,
                "version": 1,
                "gameVersion": GV,
                "relations": list(meta.get("relations") or []),
                "history": [],
            }
            apply_article(entry, merged, slug)
            append_history(entry, NOTE + " Nouvelle fiche déjà en ligne (v43c, t422u).")
            records.append(entry)
            by_id[eid] = len(records) - 1
            new_lot.append(entry)
            report["inserted"].append(eid)
        else:
            previous = records[by_id[eid]]
            entry = deepcopy(previous)
            entry["version"] = int(previous.get("version") or 0) + 1
            apply_article(entry, merged, slug)
            append_history(entry, NOTE)
            records[by_id[eid]] = entry
            rev_lot.append(entry)
            report["revised"].append(eid)

    # Cross-link the existing dungeon fiche to the new news article, without rewriting its body.
    dungeon_id = "forever-dungeon-blackmaw-hold"
    if dungeon_id in by_id:
        dungeon = deepcopy(records[by_id[dungeon_id]])
        rel = list(dungeon.get("relations") or [])
        if "article-blackmaw-hold-abuse-actions" not in rel:
            rel.append("article-blackmaw-hold-abuse-actions")
            dungeon["relations"] = rel
            dungeon["version"] = int(dungeon.get("version") or 0) + 1
            dungeon["updatedAt"] = NOW
            append_history(dungeon, NOTE + " Relation ajoutée vers l’actualité Blackmaw déjà en ligne.")
            records[by_id[dungeon_id]] = dungeon
            rev_lot.append(dungeon)
            report["revised"].append(dungeon_id)

    ids = [e["id"] for e in records]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate IDs in compiled runtime")

    LOTS.mkdir(parents=True, exist_ok=True)
    (LOTS / "v43e-new.entries.json").write_text(json.dumps(new_lot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (LOTS / "v43e-rev.entries.json").write_text(json.dumps(rev_lot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report.update({"output": "pipeline/data/entries-runtime-v43e.json", "entries": len(records)})
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    wiki = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_WIKI
    sys.exit(main(wiki))
