#!/usr/bin/env python3
"""Deterministic, rerunnable loot import. Staging -> Forever-client filter -> aggregate -> public index.

Does not fetch or scrape the web. Reads pipeline/data/staging/loot/*.json only.
Never overwrites a verified official Forever rate with an empty or less reliable one.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "lib"))
from loot_rates import aggregate_rates

STAGING = ROOT / "pipeline/data/staging/loot"
INTERNAL = ROOT / "pipeline/data/internal/loot"
PUBLIC = ROOT / "wiki/loot-index.json"
CLIENT_ITEMS = Path("/workspace/polestar-work/items/forever-items-70862.json")
CLIENT_ITEMS_ALT = Path("/workspace/polestar-work/items/forever-client-items-70862.json")


def forever_item_ids() -> set[int]:
    ids: set[int] = set()
    for path in (CLIENT_ITEMS, CLIENT_ITEMS_ALT):
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("items") or {}
        if isinstance(items, dict):
            for k in items:
                try:
                    ids.add(int(k))
                except ValueError:
                    continue
        elif isinstance(items, list):
            for it in items:
                if isinstance(it, dict) and it.get("id") is not None:
                    ids.add(int(it["id"]))
    return ids


def load_staging() -> list[dict]:
    rows = []
    if not STAGING.is_dir():
        return rows
    for path in sorted(STAGING.glob("*.json")):
        if path.name.startswith("_"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        recs = data.get("relations") if isinstance(data, dict) else data
        meta = data.get("meta") if isinstance(data, dict) else {}
        if not isinstance(recs, list):
            continue
        for rec in recs:
            if not isinstance(rec, dict):
                continue
            rec = dict(rec)
            rec.setdefault("origin", meta.get("origin"))
            rec.setdefault("version", meta.get("version") or meta.get("clientBuild"))
            rec["_file"] = path.name
            rec["_licence"] = meta.get("licence") or meta.get("license")
            rows.append(rec)
    return rows


def main() -> int:
    forever_ids = forever_item_ids()
    staged = load_staging()
    kept = []
    skipped_not_in_client = 0
    for rec in staged:
        try:
            item_id = int(rec["itemId"])
        except (KeyError, TypeError, ValueError):
            continue
        if forever_ids and item_id not in forever_ids:
            skipped_not_in_client += 1
            continue
        source_id = rec.get("sourceId") or rec.get("source_id")
        if not source_id:
            continue
        kept.append(rec)

    groups: dict[tuple, list] = {}
    for rec in kept:
        key = (int(rec["itemId"]), str(rec.get("sourceId") or rec.get("source_id")), str(rec.get("sourceType") or rec.get("source_type") or "creature"))
        groups.setdefault(key, []).append(rec)

    public_rows = []
    internal_rows = []
    official_rates = 0
    observed_rates = 0
    empty_rates = 0
    today = date.today().isoformat()
    for (item_id, source_id, source_type), recs in sorted(groups.items()):
        obs = []
        qty_min = qty_max = None
        icon = rarity = difficulty = conditions = None
        names = {"fr": None, "en": None}
        for rec in recs:
            obs.append({
                "rate": rec.get("rate") if rec.get("rate") is not None else rec.get("dropRate"),
                "unit": rec.get("unit"),
                "n": rec.get("n") or rec.get("sample") or rec.get("sample_size"),
                "origin": rec.get("origin"),
                "official_forever": bool(rec.get("official_forever")),
                "kind": rec.get("kind") or ("official" if rec.get("official_forever") else "observed"),
                "version": rec.get("version"),
            })
            for qk, slot in (("qtyMin", "min"), ("qty_min", "min"), ("qtyMax", "max"), ("qty_max", "max")):
                val = rec.get(qk)
                if val is None:
                    continue
                if slot == "min":
                    qty_min = val if qty_min is None else min(qty_min, val)
                else:
                    qty_max = val if qty_max is None else max(qty_max, val)
            icon = icon or rec.get("icon")
            rarity = rarity or rec.get("rarity") or rec.get("quality")
            difficulty = difficulty or rec.get("difficulty")
            conditions = conditions or rec.get("conditions")
            if rec.get("name_fr"):
                names["fr"] = rec["name_fr"]
            if rec.get("name_en"):
                names["en"] = rec["name_en"]
        rate = aggregate_rates(obs)
        if rate and rate.get("precedence") == "forever-official":
            official_rates += 1
        elif rate:
            observed_rates += 1
        else:
            empty_rates += 1
        public_rows.append({
            "itemId": item_id,
            "sourceId": source_id,
            "sourceType": source_type,
            "name": {k: v for k, v in names.items() if v},
            "icon": icon,
            "rarity": rarity,
            "qtyMin": qty_min,
            "qtyMax": qty_max,
            "difficulty": difficulty,
            "conditions": conditions,
            "rate": ({
                "display": rate["display"],
                "value": rate["value"],
                "approx": rate["approx"],
                "kind": rate["kind"],
                "originLabel": rate["originLabel"],
                "tooltip": rate["tooltip"],
            } if rate else None),
        })
        internal_rows.append({
            "itemId": item_id,
            "sourceId": source_id,
            "sourceType": source_type,
            "observations": rate["observations"] if rate else [o for o in obs],
            "importedAt": today,
            "files": sorted({r["_file"] for r in recs}),
        })

    INTERNAL.mkdir(parents=True, exist_ok=True)
    (INTERNAL / "relations.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in internal_rows),
        encoding="utf-8",
    )
    PUBLIC.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "generated": today,
        "relations": public_rows,
        "stats": {
            "pairs": len(public_rows),
            "officialForeverRates": official_rates,
            "observedOrAverageRates": observed_rates,
            "emptyRates": empty_rates,
            "stagedRows": len(staged),
            "skippedNotInForeverClient": skipped_not_in_client,
        },
    }
    PUBLIC.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    (INTERNAL / "import-report.json").write_text(json.dumps(payload["stats"], indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["stats"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
