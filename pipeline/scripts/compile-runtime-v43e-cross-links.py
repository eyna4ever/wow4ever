#!/usr/bin/env python3
"""Reintegrate v40-cross-links.json as entry.relations in the compiled runtime.

Only unique (source, target) pairs already listed in the lot, pointing at an
existing runtime entry, and present as FR/EN links in the local v43e package.
Does not invent links, does not run import.mjs, does not regenerate or deploy.
"""
from __future__ import annotations

import json
import re
import sys
from copy import deepcopy
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = DATA / "entries-runtime-v43e.json"
OUT = DATA / "entries-runtime-v43e.json"
LOT = DATA / "lots" / "completion" / "v40-cross-links.json"
LOTS_OUT = DATA / "lots" / "v43e"
DEFAULT_WIKI = Path("/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki")
ACTOR = "Koa"
NOW = "2026-11-28T21:32:00.000Z"
NOTE = (
    "Réintégration pipeline (t435u) : relations v40-cross-links déjà présentes "
    "dans le paquet v43e. Pas une nouvelle publication ni un déploiement."
)

c43e = SourceFileLoader("c43e", str(Path(__file__).with_name("compile-runtime-v43e.py"))).load_module()
c43e.NOW = NOW


def paths_in(text: str) -> list[str]:
    return re.findall(r"/[a-z]{2}/[A-Za-z0-9_./-]+/", text or "")


def index_paths(wiki: Path) -> tuple[dict, dict]:
    index = json.loads((wiki / "search-index.json").read_text(encoding="utf-8"))
    urls = {e["id"]: e["url"] for e in index["entries"]}
    path_to_id = {}
    for eid, u in urls.items():
        for lang in ("fr", "en"):
            rel = "/" + u[lang].strip("/") + "/"
            path_to_id[rel] = eid
    return urls, path_to_id


def href_in_page(html: str, href: str) -> bool:
    if not href or not html:
        return False
    variants = {href, href.rstrip("/"), href.strip("/"), href.rstrip("/") + "/"}
    return any(v and v in html for v in variants)


def collect_pairs(lot: dict, path_to_id: dict) -> list[dict]:
    """Unique directed pairs from the lot, with lot paths when given."""
    acc = {}
    for page in lot["pages"]:
        src = page["page_id"]
        for ins in page.get("insertions") or []:
            for link in ins.get("add_links") or []:
                key = (src, link["to_id"])
                rec = acc.setdefault(key, {"src": src, "to_id": link["to_id"], "to_fr": set(), "to_en": set(), "origins": set()})
                if link.get("to_fr"):
                    rec["to_fr"].add(link["to_fr"])
                if link.get("to_en"):
                    rec["to_en"].add(link["to_en"])
                rec["origins"].add("add_link")
            if ins.get("to_id"):
                key = (src, ins["to_id"])
                rec = acc.setdefault(key, {"src": src, "to_id": ins["to_id"], "to_fr": set(), "to_en": set(), "origins": set()})
                rec["origins"].add("insertion_to_id")
                for lang, field in (("fr", "text_fr"), ("en", "text_en")):
                    for path in paths_in(ins.get(field) or ""):
                        rec[f"to_{lang}"].add(path)
            if ins.get("status") == "already-on-page":
                frs = paths_in(ins.get("recipe_cell_fr") or "")
                ens = paths_in(ins.get("recipe_cell_en") or "")
                to_ids = {path_to_id[p] for p in frs + ens if p in path_to_id}
                for to_id in to_ids:
                    key = (src, to_id)
                    rec = acc.setdefault(key, {"src": src, "to_id": to_id, "to_fr": set(), "to_en": set(), "origins": set()})
                    rec["origins"].add("already-on-page")
                    rec["to_fr"].update(p for p in frs if path_to_id.get(p) == to_id)
                    rec["to_en"].update(p for p in ens if path_to_id.get(p) == to_id)
    out = []
    for rec in acc.values():
        out.append({
            "src": rec["src"],
            "to_id": rec["to_id"],
            "to_fr": sorted(rec["to_fr"]),
            "to_en": sorted(rec["to_en"]),
            "origins": sorted(rec["origins"]),
        })
    out.sort(key=lambda r: (r["src"], r["to_id"]))
    return out


def page_html(wiki: Path, urls: dict, eid: str, lang: str) -> str | None:
    rel = (urls.get(eid) or {}).get(lang)
    if not rel:
        return None
    path = wiki / rel.strip("/") / "index.html"
    return path.read_text(encoding="utf-8") if path.is_file() else None


def pair_matches_live(pair: dict, wiki: Path, urls: dict) -> dict:
    issues = []
    html_ok = True
    for lang in ("fr", "en"):
        html = page_html(wiki, urls, pair["src"], lang)
        if html is None:
            issues.append(f"{lang}: page source absente du paquet v43e")
            html_ok = False
            continue
        hrefs = list(pair[f"to_{lang}"])
        if not hrefs:
            target = urls.get(pair["to_id"], {}).get(lang)
            if target:
                hrefs = ["/" + target.strip("/") + "/"]
        if not any(href_in_page(html, h) for h in hrefs):
            issues.append(f"{lang}: aucun chemin {hrefs} dans le HTML live")
            html_ok = False
        # If lot paths exist, they must match the live target page path
        live = urls.get(pair["to_id"], {}).get(lang)
        if live:
            live_n = "/" + live.strip("/") + "/"
            for h in pair[f"to_{lang}"]:
                if h.rstrip("/") + "/" != live_n:
                    issues.append(f"{lang}: chemin lot {h} ≠ index {live_n}")
                    html_ok = False
    return {"ok": html_ok and not issues, "issues": issues}


def main(wiki: Path = DEFAULT_WIKI) -> int:
    records = json.loads(SEED.read_text(encoding="utf-8"))
    by_id = {e["id"]: i for i, e in enumerate(records)}
    lot = json.loads(LOT.read_text(encoding="utf-8"))
    urls, path_to_id = index_paths(wiki)
    pairs = collect_pairs(lot, path_to_id)

    report = {
        "pairs": len(pairs),
        "added": [],
        "already": [],
        "skipped": [],
        "errors": [],
        "revised": [],
    }
    additions = {}  # src -> [to_id]

    for pair in pairs:
        src, to_id = pair["src"], pair["to_id"]
        if src not in by_id:
            report["skipped"].append({**pair, "reason": "source absente du runtime"})
            continue
        if to_id not in by_id:
            report["skipped"].append({**pair, "reason": "cible absente du runtime (non inventée)"})
            continue
        live = pair_matches_live(pair, wiki, urls)
        if not live["ok"]:
            report["skipped"].append({**pair, "reason": "ne correspond pas aux liens du paquet v43e", "issues": live["issues"]})
            continue
        rel = list(records[by_id[src]].get("relations") or [])
        if to_id in rel:
            report["already"].append({"src": src, "to_id": to_id})
        else:
            additions.setdefault(src, []).append(to_id)
            report["added"].append({"src": src, "to_id": to_id})

    for src, targets in additions.items():
        entry = deepcopy(records[by_id[src]])
        rel = list(entry.get("relations") or [])
        for to_id in targets:
            if to_id not in rel:
                rel.append(to_id)
        entry["relations"] = rel
        entry["version"] = int(entry.get("version") or 0) + 1
        c43e.append_history(entry, NOTE)
        records[by_id[src]] = entry
        report["revised"].append(src)

    LOTS_OUT.mkdir(parents=True, exist_ok=True)
    snapshot = {
        "added": report["added"],
        "already": report["already"],
        "skipped": report["skipped"],
        "revised": report["revised"],
        "pairs": report["pairs"],
    }
    (LOTS_OUT / "v43e-cross-links-relations.json").write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report["output"] = "pipeline/data/entries-runtime-v43e.json"
    report["entries"] = len(records)
    print(json.dumps({
        "pairs": report["pairs"],
        "added": len(report["added"]),
        "already": len(report["already"]),
        "skipped": len(report["skipped"]),
        "revised": report["revised"],
        "errors": report["errors"],
    }, ensure_ascii=False, indent=2))
    for item in report["skipped"]:
        print("SKIP", item)
    return 1 if report["skipped"] or report["errors"] else 0


if __name__ == "__main__":
    wiki = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_WIKI
    sys.exit(main(wiki))
