#!/usr/bin/env python3
"""Dry comparison of compiled v43e article entries against the local v43e wiki package."""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "data" / "entries-runtime-v43e.json"
DEFAULT_WIKI = Path("/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki")
REPORT = ROOT / "data" / "lots" / "v43e" / "compare-v43e-articles.json"

PAGES = {
    "forever-news-hotfixes-nov5-6": ("fr/actualites/correctifs-forever-5-et-6-novembre", "en/news/forever-hotfixes-november-5-6"),
    "forever-news-access": ("fr/actualites/abonnement-et-acces-au-jeu", "en/news/subscription-and-game-access"),
    "forever-news-podcast-series": ("fr/actualites/le-podcast-officiel-wow-forever", "en/news/the-official-wow-forever-podcast"),
    "article-blackmaw-hold-abuse-actions": ("fr/actualites/sanctions-abus-blackmaw-hold", "en/news/blackmaw-hold-abuse-actions"),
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
    match = re.search(r'id="(?:en-bref|introduction)".*?<p>(.*?)</p>', page, re.S)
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
        "covers_ids": all(i in by_id for i in PAGES),
        "pages": {},
        "gaps": [],
        "checks": {},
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
                report["gaps"].append(f"{eid} {lang}: title mismatch")
            if not cmp["lead_match"]:
                report["gaps"].append(f"{eid} {lang}: lead mismatch")
            for phrase in cmp["missing_in_html"]:
                report["gaps"].append(f"{eid} {lang}: lot phrase absent from v43e page: {phrase[:160]}")
        report["pages"][eid] = page_report

    hot = by_id.get("forever-news-hotfixes-nov5-6", {})
    access = by_id.get("forever-news-access", {})
    pod = by_id.get("forever-news-podcast-series", {})
    report["checks"] = {
        "hotfix_title_fr_25": (hot.get("title") or {}).get("fr", "").startswith("Correctifs Forever du 5 au 25 novembre"),
        "hotfix_has_nov25_section": any(s.get("id") == "details-nov25" for s in (hot.get("article") or {}).get("sections") or []),
        "hotfix_has_issues_box": any(s.get("id") == "problemes-en-cours" for s in (hot.get("article") or {}).get("sections") or []),
        "access_has_celebration_pass": any(s.get("id") == "passe-celebration" for s in (access.get("article") or {}).get("sections") or []),
        "podcast_mentions_episode_8": "Épisode 8" in ((pod.get("description") or {}).get("fr") or "") and "Episode 8" in ((pod.get("description") or {}).get("en") or ""),
        "blackmaw_present": "article-blackmaw-hold-abuse-actions" in by_id,
    }
    for key, ok in report["checks"].items():
        if not ok:
            report["gaps"].append(f"check failed: {key}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.out),
        "covers_ids": report["covers_ids"],
        "entries": report["runtime_entries"],
        "gaps": len(report["gaps"]),
        "checks": report["checks"],
    }, ensure_ascii=False, indent=2))
    for gap in report["gaps"]:
        print(gap)
    return 0 if report["covers_ids"] and not report["gaps"] else 1


if __name__ == "__main__":
    sys.exit(main())
