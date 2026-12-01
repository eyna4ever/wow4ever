#!/usr/bin/env python3
"""Build Atlas search-focus coordinates from foreverfraddons/forever-db (GPL-3.0).

Source (local cache, not committed): /workspace/foreverfraddons-db/forever.json
  downloaded from https://github.com/foreverfraddons/forever-db/releases/download/latest/forever.json.gz

Keeps only npc / object / quest IDs already in the Wowkipedia Forever catalog,
and only points that fall on the 50 Atlas maps. Converts map spots 0–1000 → 0–100
by dividing by 10. Does not invent coordinates, does not clamp, does not convert
world coordinates (spw) itself — uses forever-db's own map tables spz (all Forever
map positions) and spm (map spots / recordings). Community-estimated pins are
not included.
"""
from __future__ import annotations

import collections
import gzip
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path("/workspace/foreverfraddons-db/forever.json")
LICENSE_SRC = Path("/workspace/foreverfraddons-db/LICENSE-DATA.txt")
ATLAS = ROOT / "wiki/atlas-data.json"
CATALOG = ROOT / "wiki/assets/search/v49"
OUT_DIR = ROOT / "wiki/assets/atlas/positions-forever-491e16"
REPORT = ROOT / "pipeline/data/atlas/positions-forever-491e16-report.json"
TOKEN = "491e16"


def load_catalog_ids_and_names():
    ids = {}
    for path in sorted(CATALOG.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        rows = data.get("e") if isinstance(data, dict) else data
        if not rows:
            continue
        for row in rows:
            mid = row[0]
            if not mid or ":" not in mid:
                continue
            typ = mid.split(":", 1)[0]
            if typ not in ("npc", "object", "quest"):
                continue
            fr = row[2] if len(row) > 2 else ""
            en = row[3] if len(row) > 3 else ""
            # first occurrence wins; catalog chunks should be unique
            if mid not in ids:
                ids[mid] = {"fr": fr or en or "", "en": en or fr or ""}
    return ids


def iter_pairs(pts):
    if not isinstance(pts, (list, tuple)):
        return
    for i in range(0, len(pts) - 1, 2):
        yield pts[i], pts[i + 1]


def add_table(bucket, table, our_maps):
    skipped_range = 0
    skipped_map = 0
    added = 0
    for key, maps in table.items():
        if not isinstance(maps, dict):
            continue
        if key.startswith("c"):
            mid = f"npc:{key[1:]}"
            kind = "npc"
        elif key.startswith("o"):
            mid = f"object:{key[1:]}"
            kind = "object"
        elif key.startswith("q"):
            mid = f"quest:{key[1:]}"
            kind = "quest"
        else:
            continue
        for map_s, pts in maps.items():
            try:
                map_id = int(map_s)
            except (TypeError, ValueError):
                skipped_map += 1
                continue
            if map_id not in our_maps:
                skipped_map += 1
                continue
            for x, y in iter_pairs(pts):
                try:
                    xf, yf = float(x) / 10.0, float(y) / 10.0
                except (TypeError, ValueError):
                    skipped_range += 1
                    continue
                if not (0 <= xf <= 100 and 0 <= yf <= 100):
                    skipped_range += 1
                    continue
                rec = bucket.setdefault(mid, {"kind": kind, "points": collections.defaultdict(set)})
                rec["points"][map_id].add((round(xf, 2), round(yf, 2)))
                added += 1
    return added, skipped_range, skipped_map


def main():
    if not SRC.is_file():
        raise SystemExit(f"missing source {SRC}")
    ad = json.loads(ATLAS.read_text(encoding="utf-8"))
    zone_by_map = {int(z["map"]): z for z in ad["zones"]}
    our_maps = set(zone_by_map)
    catalog = load_catalog_ids_and_names()

    src = json.loads(SRC.read_text(encoding="utf-8"))
    meta = src.get("meta") or {}
    bucket = {}
    add_spz, skip_r_z, skip_m_z = add_table(bucket, src.get("spz") or {}, our_maps)
    add_spm, skip_r_m, skip_m_m = add_table(bucket, src.get("spm") or {}, our_maps)
    add_qsp, skip_r_q, skip_m_q = add_table(
        bucket,
        {f"q{k}": v for k, v in (src.get("qsp") or {}).items()},
        our_maps,
    )

    # Restrict to catalog entries only.
    kept = {}
    off_catalog = 0
    for mid, rec in bucket.items():
        if mid not in catalog:
            off_catalog += 1
            continue
        kept[mid] = rec

    # Wipe output dir files we own, keep structure
    if OUT_DIR.exists():
        for p in OUT_DIR.iterdir():
            if p.is_file():
                p.unlink()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    by_map = collections.defaultdict(dict)
    index_entities = {}
    by_kind = collections.Counter()
    points_total = 0
    maps_with = set()

    for mid, rec in sorted(kept.items()):
        names = catalog[mid]
        kind = rec["kind"]
        maps = sorted(rec["points"])
        if not maps:
            continue
        index_entities[mid] = maps
        by_kind[kind] += 1
        for map_id, pts in rec["points"].items():
            zone = zone_by_map[map_id]
            locations = [
                {
                    "map": map_id,
                    "zone": zone["id"],
                    "x": x,
                    "y": y,
                    "source": "forever-db",
                }
                for x, y in sorted(pts)
            ]
            points_total += len(locations)
            maps_with.add(map_id)
            by_map[map_id][mid] = {
                "id": mid,
                "kind": kind,
                "category": "npc" if kind == "npc" else ("treasure" if kind == "object" else "quest"),
                "name": {"fr": names["fr"], "en": names["en"]},
                "source": "forever-db",
                "licence": "GPL-3.0",
                "confidence": "forever-db",
                "locations": locations,
                "maps": maps,
            }

    manifest = {
        "schema": "wk-atlas-positions/2",
        "token": TOKEN,
        "publication": "forever-db-gpl3",
        "source": "forever-db",
        "source_repo": "https://github.com/foreverfraddons/forever-db",
        "source_release": "latest",
        "source_build": meta.get("build"),
        "source_hash": meta.get("hash"),
        "licence": "GPL-3.0",
        "credit": "Positions issues de forever-db (foreverfraddons/forever-db, GPL-3.0). Conversion spm/spz 0–1000 → 0–100. Aucune coordonnée inventée.",
        "confidence_default": "forever-db",
        "counts": {
            "entities": len(index_entities),
            "points": points_total,
            "by_kind": dict(by_kind),
            "maps_with_points": len(maps_with),
            "maps_without_points": sorted(z["id"] for z in ad["zones"] if z["map"] not in maps_with),
        },
    }

    index = {
        **manifest,
        "entities": index_entities,
    }
    (OUT_DIR / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    coverage = []
    for z in ad["zones"]:
        mid_map = int(z["map"])
        ents = by_map.get(mid_map, {})
        n_pts = sum(len(e["locations"]) for e in ents.values())
        coverage.append({"map": mid_map, "id": z["id"], "name": z["name"], "entities": len(ents), "points": n_pts})
        chunk = {
            "schema": "wk-atlas-positions-zone/1",
            "token": TOKEN,
            "source": "forever-db",
            "licence": "GPL-3.0",
            "map": mid_map,
            "zone": z["id"],
            "entities": ents,
        }
        (OUT_DIR / f"{mid_map}.json").write_text(
            json.dumps(chunk, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )

    # Modifiable form for GPL-3.0 (one gzip of the extracted dataset).
    export = {"manifest": manifest, "entities": {}}
    for mid in index_entities:
        locs = []
        kind = None
        name = None
        for map_id in index_entities[mid]:
            ent = by_map[map_id][mid]
            kind = ent["kind"]
            name = ent["name"]
            locs.extend(ent["locations"])
        export["entities"][mid] = {"id": mid, "kind": kind, "name": name, "source": "forever-db", "licence": "GPL-3.0", "locations": locs}
    gz_path = OUT_DIR / "positions-forever-db.json.gz"
    with gzip.open(gz_path, "wt", encoding="utf-8") as fh:
        json.dump(export, fh, ensure_ascii=False, separators=(",", ":"))

    if LICENSE_SRC.is_file():
        shutil.copyfile(LICENSE_SRC, OUT_DIR / "LICENSE-DATA.txt")

    report = {
        "source_build": meta.get("build"),
        "source_hash": meta.get("hash"),
        "token": TOKEN,
        "publication": "forever-db-gpl3",
        "counts": manifest["counts"],
        "import": {
            "spz_pairs_on_atlas_maps": add_spz,
            "spm_pairs_on_atlas_maps": add_spm,
            "qsp_pairs_on_atlas_maps": add_qsp,
            "skipped_out_of_range": skip_r_z + skip_r_m + skip_r_q,
            "skipped_unknown_or_off_atlas_map": skip_m_z + skip_m_m + skip_m_q,
            "entities_dropped_not_in_catalog": off_catalog,
        },
        "coverage": coverage,
        "probes": {
            "npc:100": export["entities"].get("npc:100"),
            "npc:6466": export["entities"].get("npc:6466"),
            "object:36": export["entities"].get("object:36"),
        },
        "bytes": {
            "index": (OUT_DIR / "index.json").stat().st_size,
            "chunks_total": sum((OUT_DIR / f"{z['map']}.json").stat().st_size for z in ad["zones"]),
            "gzip_export": gz_path.stat().st_size,
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"entities": len(index_entities), "points": points_total, "by_kind": dict(by_kind), "maps": len(maps_with), "index_bytes": report["bytes"]["index"], "chunks_bytes": report["bytes"]["chunks_total"], "gzip_bytes": report["bytes"]["gzip_export"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
