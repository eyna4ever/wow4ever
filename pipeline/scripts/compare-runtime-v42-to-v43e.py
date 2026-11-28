#!/usr/bin/env python3
"""Dry comparison of the compiled v42 runtime against local v43e wiki pages (no deploy, no rewrite)."""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "data" / "entries-runtime-v42.json"
DEFAULT_WIKI = Path("/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki")
REPORT = ROOT / "data" / "lots" / "v42" / "compare-v42-v43e.json"

# The 5 Collection pages that produced the 10 v41-vs-v43e gaps, plus the 10 new v42 material pages.
PAGES = {
    "forever-items-collections": ("fr/objets/collections", "en/items/collections"),
    "forever-items-mounts": ("fr/objets/montures", "en/items/mounts"),
    "forever-items-pets": ("fr/objets/mascottes", "en/items/companion-pets"),
    "forever-items-toys": ("fr/objets/jouets", "en/items/toys"),
    "forever-legacy-rewards": ("fr/quetes/recompenses-heritage", "en/quests/legacy-rewards"),
    "forever-professions-materials": ("fr/metiers/materiaux", "en/professions/materials"),
    "forever-professions-materials-cuirs": ("fr/metiers/materiaux-cuirs-peaux", "en/professions/materials-leather-hides"),
    "forever-professions-materials-divers": ("fr/metiers/materiaux-composants-divers", "en/professions/materials-other-reagents"),
    "forever-professions-materials-elements": ("fr/metiers/materiaux-elements-enchantement", "en/professions/materials-elemental-enchanting"),
    "forever-professions-materials-herbes": ("fr/metiers/materiaux-herbes", "en/professions/materials-herbs"),
    "forever-professions-materials-minerais": ("fr/metiers/materiaux-minerais-barres-pierres", "en/professions/materials-ore-bars-stone"),
    "forever-professions-materials-objets": ("fr/metiers/materiaux-objets-utilises", "en/professions/materials-items-used"),
    "forever-professions-materials-pieces": ("fr/metiers/materiaux-pieces-ingenierie", "en/professions/materials-engineering-parts"),
    "forever-professions-materials-tissus": ("fr/metiers/materiaux-tissus", "en/professions/materials-cloth"),
    "forever-professions-materials-viandes": ("fr/metiers/materiaux-viandes-ingredients", "en/professions/materials-meat-ingredients"),
}

# Exact lead/phrase mismatches reported for v41 vs v43e (10 gaps).
PREVIOUS_V42_GAPS = {
    "forever-items-collections fr: lot phrase absent from v43e page: Obtention indiquée pour 28 montures, 22 mascottes et 8 jouets ; les autres sont rangés par faction et niveau, sans rien inventer.",
    "forever-items-collections en: lot phrase absent from v43e page: Acquisition given for 28 mounts, 22 pets and 8 toys; the others are sorted by faction and level, without inventing anything.",
    "forever-items-mounts fr: lead mismatch",
    "forever-items-mounts fr: lot phrase absent from v43e page: 127 montures de WoW Forever, chacune avec son icône du jeu : nom officiel français et anglais, faction, niveau, prix inscrit dans les fichiers du jeu et effet. ",
    "forever-items-mounts en: lead mismatch",
    "forever-items-mounts en: lot phrase absent from v43e page: 127 WoW Forever mounts, each with its game icon: official French and English name, faction, level, price recorded in the game files and effect. Acquisition is g",
    "forever-items-toys fr: lead mismatch",
    "forever-items-toys en: lead mismatch",
    "forever-legacy-rewards fr: lot phrase absent from v43e page: Toutes les montures, mascottes et jouets, avec image du jeu et obtention : /fr/objets/collections/ (montures : /fr/objets/montures/, mascottes : /fr/objets/masc",
    "forever-legacy-rewards en: lot phrase absent from v43e page: All mounts, pets and toys, with game image and acquisition: /en/items/collections/ (mounts: /en/items/mounts/, pets: /en/items/companion-pets/, toys: /en/items/",
}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def inner_text(fragment: str) -> str:
    fragment = re.sub(r"<sup class=\"cite\">.*?</sup>", "", fragment, flags=re.S)
    fragment = re.sub(r"<span class=\"status-pill[^\"]*\">.*?</span>", "", fragment, flags=re.S)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return normalize(fragment)


def article_text(page: str) -> str:
    match = re.search(r"<article\b[^>]*>(.*)</article>", page, re.S)
    body = match.group(1) if match else page
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S)
    return inner_text(body)


def lead_text(page: str) -> str:
    match = re.search(r'id="en-bref".*?<p>(.*?)</p>', page, re.S)
    return inner_text(match.group(1)) if match else ""


def title_text(page: str) -> str:
    match = re.search(r'id="page-title"[^>]*>(.*?)</h1>', page, re.S)
    return inner_text(match.group(1)) if match else ""


def walk_lang(obj, lang: str, acc: list) -> list:
    if isinstance(obj, dict):
        value = obj.get(lang)
        if isinstance(value, str) and value.strip():
            acc.append(normalize(value))
        for key, child in obj.items():
            if key in {"src", "id", "key", "url", "slug", "format"}:
                continue
            walk_lang(child, lang, acc)
    elif isinstance(obj, list):
        for child in obj:
            walk_lang(child, lang, acc)
    return acc


def paths_in(text: str) -> list:
    return re.findall(r"/[a-z]{2}/[A-Za-z0-9_./-]+/", text)


def phrase_present(phrase: str, body: str, raw_html: str) -> bool:
    if phrase in body:
        return True
    hrefs = paths_in(phrase)
    if hrefs and all(p in raw_html for p in hrefs):
        return True
    return False


def compare_page(entry: dict, lang: str, page: str) -> dict:
    title = (entry.get("title") or {}).get(lang) or ""
    lead = ((entry.get("article") or {}).get("lead") or {}).get(lang) or ""
    phrases = walk_lang(entry.get("article") or {}, lang, [])
    body = article_text(page)
    missing = [p for p in phrases if len(p) >= 24 and not phrase_present(p, body, page)]
    return {
        "title_match": normalize(title) == title_text(page) if title else False,
        "lead_match": normalize(lead) == lead_text(page) if lead else False,
        "html_title": title_text(page),
        "entry_lead": lead,
        "html_lead": lead_text(page),
        "phrases": len(phrases),
        "missing_in_html": missing,
    }


def gap_line(eid: str, lang: str, kind: str, detail: str = "") -> str:
    if kind == "lead":
        return f"{eid} {lang}: lead mismatch"
    if kind == "title":
        return f"{eid} {lang}: title mismatch"
    if kind == "phrase":
        return f"{eid} {lang}: lot phrase absent from v43e page: {detail[:160]}"
    return f"{eid} {lang}: {kind}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wiki", type=Path, default=DEFAULT_WIKI)
    parser.add_argument("--runtime", type=Path, default=RUNTIME)
    parser.add_argument("--out", type=Path, default=REPORT)
    args = parser.parse_args()
    records = json.loads(args.runtime.read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in records}
    report = {
        "runtime": str(args.runtime),
        "wiki": str(args.wiki),
        "runtime_entries": len(records),
        "covers_v42_ids": all(i in by_id for i in PAGES),
        "pages": {},
        "gaps": [],
        "previous_v42_gaps_remaining": [],
    }
    for eid, (fr_path, en_path) in PAGES.items():
        entry = by_id.get(eid)
        if entry is None:
            report["gaps"].append(f"missing from runtime: {eid}")
            continue
        page_report = {"id": eid, "status": entry.get("status")}
        for lang, rel in (("fr", fr_path), ("en", en_path)):
            path = args.wiki / rel / "index.html"
            if not path.is_file():
                page_report[lang] = {"error": f"page not found: {path}"}
                report["gaps"].append(f"{eid} {lang}: page not found")
                continue
            html_page = path.read_text(encoding="utf-8")
            cmp = compare_page(entry, lang, html_page)
            page_report[lang] = cmp
            if not cmp["title_match"]:
                report["gaps"].append(gap_line(eid, lang, "title"))
            if not cmp["lead_match"]:
                report["gaps"].append(gap_line(eid, lang, "lead"))
            for phrase in cmp["missing_in_html"]:
                report["gaps"].append(gap_line(eid, lang, "phrase", phrase))
        report["pages"][eid] = page_report
    report["previous_v42_gaps_remaining"] = [g for g in report["gaps"] if g in PREVIOUS_V42_GAPS or any(g.startswith(p[:80]) for p in PREVIOUS_V42_GAPS)]
    # tighter: prefix match for truncated phrase lines
    remaining = []
    for prev in PREVIOUS_V42_GAPS:
        if any(g == prev or g.startswith(prev.rstrip()) or prev.startswith(g.rstrip()) for g in report["gaps"]):
            remaining.append(prev)
    report["previous_v42_gaps_remaining"] = remaining
    report["previous_v42_gaps_cleared"] = len(PREVIOUS_V42_GAPS) - len(remaining)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.out),
        "covers_v42_ids": report["covers_v42_ids"],
        "entries": report["runtime_entries"],
        "gaps": len(report["gaps"]),
        "previous_v42_gaps_cleared": report["previous_v42_gaps_cleared"],
        "previous_v42_gaps_remaining": len(report["previous_v42_gaps_remaining"]),
    }, ensure_ascii=False, indent=2))
    for gap in report["gaps"]:
        print(gap)
    return 0 if report["covers_v42_ids"] else 1


if __name__ == "__main__":
    sys.exit(main())
