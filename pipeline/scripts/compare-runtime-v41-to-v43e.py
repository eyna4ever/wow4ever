#!/usr/bin/env python3
"""Dry comparison of the compiled v41 runtime against local v43e wiki pages (no deploy, no rewrite)."""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "data" / "entries-runtime-v41.json"
DEFAULT_WIKI = Path("/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki")
REPORT = ROOT / "data" / "lots" / "collections" / "compare-v41-v43e.json"

PAGES = {
    "forever-items-collections": ("fr/objets/collections", "en/items/collections"),
    "forever-items-mounts": ("fr/objets/montures", "en/items/mounts"),
    "forever-items-pets": ("fr/objets/mascottes", "en/items/companion-pets"),
    "forever-items-toys": ("fr/objets/jouets", "en/items/toys"),
    "forever-legacy-rewards": ("fr/quetes/recompenses-heritage", "en/quests/legacy-rewards"),
}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def inner_text(fragment: str) -> str:
    fragment = re.sub(r"<sup class=\"cite\">.*?</sup>", "", fragment, flags=re.S)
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


def compare_page(entry: dict, lang: str, page: str) -> dict:
    title = (entry.get("title") or {}).get(lang) or ""
    lead = ((entry.get("article") or {}).get("lead") or {}).get(lang) or ""
    phrases = walk_lang(entry.get("article") or {}, lang, [])
    body = article_text(page)
    missing = [p for p in phrases if len(p) >= 24 and p not in body]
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
        "covers_v41_ids": all(i in by_id for i in PAGES),
        "pages": {},
        "gaps": [],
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
            cmp = compare_page(entry, lang, path.read_text(encoding="utf-8"))
            page_report[lang] = cmp
            if not cmp["title_match"]:
                report["gaps"].append(f"{eid} {lang}: title mismatch")
            if not cmp["lead_match"]:
                report["gaps"].append(f"{eid} {lang}: lead mismatch")
            for phrase in cmp["missing_in_html"]:
                report["gaps"].append(f"{eid} {lang}: lot phrase absent from v43e page: {phrase[:160]}")
        report["pages"][eid] = page_report
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(args.out), "covers_v41_ids": report["covers_v41_ids"], "gaps": len(report["gaps"]), "entries": report["runtime_entries"]}, ensure_ascii=False, indent=2))
    for gap in report["gaps"]:
        print(gap)
    return 0 if report["covers_v41_ids"] else 1


if __name__ == "__main__":
    sys.exit(main())
