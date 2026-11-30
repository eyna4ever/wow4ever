#!/usr/bin/env python3
"""elite-06: attach official/existing French names to Atlas and zone-map filters.

Only names we actually have from official AreaTable / GameObjects (CDN, read-only)
or from existing atlas-data FR fields. Never invent a translation. Never join
GameObject ids to NPC ids.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
DB2_DIR = ROOT / "pipeline/data/lots/v42-research/db2"
EXTRACT = ROOT / "pipeline/data/atlas/official-locale-fr.json"
COUNTS = ROOT / "pipeline/data/atlas/elite06-fr-counts.json"
SEARCH = WIKI / "assets/atlas/search-v49.json"
MARKERS = ROOT / "pipeline/data/atlas/markers-v49.json"
ATLAS_DATA = WIKI / "atlas-data.json"
TOKEN_OLD = "491e06"
TOKEN_NEW = "491e07"
PAREN_EN = re.compile(r"\s*\([^)]+\)\s*$")
PLACE_PREFIX = {"zone", "settlement", "instance", "poi", "subzone", "area"}
OBJ_PREFIX = {"object", "treasure", "ore", "herb"}
PLACE_CAT = {"zone", "settlement", "instance", "poi", "city"}
OBJ_KIND = {"object", "treasure", "ore", "herb"}


def norm(s: str) -> str:
    if not s:
        return ""
    s = s.replace("’", "'").replace("‘", "'").replace("`", "'")
    s = PAREN_EN.sub("", s)
    return unicodedata.normalize("NFC", s).strip().casefold()


def prefer_fr(en: str, candidates, preferred: str | None = None) -> str | None:
    cands = sorted({c for c in candidates if c})
    if not cands:
        return None
    if preferred and preferred in cands:
        return preferred
    if preferred:
        n = norm(preferred)
        for c in cands:
            if norm(c) == n:
                return preferred
    noparen = [c for c in cands if not PAREN_EN.search(c)]
    pool = noparen or cands
    differ = [c for c in pool if norm(c) != norm(en)]
    if differ:
        pool = differ
    if len({norm(c) for c in pool}) == 1:
        typ = [c for c in pool if "’" in c or "‘" in c]
        return typ[0] if typ else sorted(pool, key=len)[0]
    return None  # genuinely ambiguous — do not invent a choice


def load_db2():
    sys.path.insert(0, str(ROOT / "outils/v41-collections"))
    # Repo parser looks at outils/cache/dbd; official defs live in the V21 cache.
    import db2  # type: ignore

    defs = Path("/workspace/wowkipedia-v21-elite/collections-v41/cache/dbd/definitions")
    if defs.is_dir():
        db2.DBD = defs

    def read(name, loc):
        return db2.read(DB2_DIR / f"{name}.{loc}.db2", name)

    area_en, area_fr = read("AreaTable", "enUS"), read("AreaTable", "frFR")
    go_en, go_fr = read("GameObjects", "enUS"), read("GameObjects", "frFR")
    return area_en, area_fr, go_en, go_fr


def build_maps():
    atlas = json.loads(ATLAS_DATA.read_text(encoding="utf-8"))
    atlas_pref = {}
    for z in atlas["zones"]:
        n = z.get("name") or {}
        if n.get("en") and n.get("fr"):
            atlas_pref[n["en"]] = n["fr"]

    if EXTRACT.exists() and not (
        (DB2_DIR / "AreaTable.frFR.db2").exists()
        and Path("/workspace/wowkipedia-v21-elite/collections-v41/cache/dbd/definitions").is_dir()
    ):
        data = json.loads(EXTRACT.read_text(encoding="utf-8"))
        return data["area_map"], {int(k): tuple(v) for k, v in data["go_id"].items()}, data["go_map"], atlas_pref, data

    area_en, area_fr, go_en, go_fr = load_db2()
    en2frs = defaultdict(set)
    for i, row in area_en.items():
        en = (row.get("AreaName_lang") or "").strip()
        fr = (area_fr[i].get("AreaName_lang") or "").strip() if i in area_fr else ""
        if en and fr:
            en2frs[en].add(fr)
    area_map, area_ambig = {}, {}
    for en, frs in en2frs.items():
        fr = prefer_fr(en, frs, atlas_pref.get(en))
        if fr:
            area_map[en] = fr
        else:
            area_ambig[en] = sorted(frs)

    go_id = {}
    go_en2frs = defaultdict(set)
    for i, row in go_en.items():
        en = (row.get("Name_lang") or "").strip()
        fr = (go_fr[i].get("Name_lang") or "").strip() if i in go_fr else ""
        go_id[int(i)] = [en, fr]
        if en and fr:
            go_en2frs[en].add(fr)
    go_map, go_ambig = {}, {}
    for en, frs in go_en2frs.items():
        fr = prefer_fr(en, frs)
        if fr:
            go_map[en] = fr
        else:
            go_ambig[en] = sorted(frs)

    extract = {
        "source": "Official AreaTable and GameObjects WDC5 DB2 (pipeline/data/lots/v42-research/db2), locales enUS/frFR, client Forever 1.60. Read-only. Existing atlas-data FR names are preferred over official parenthetical forms.",
        "rules": {
            "no_invention": True,
            "no_gameobject_id_to_npc": True,
            "prefer_atlas_data_fr": True,
            "skip_ambiguous": True,
        },
        "area_map": area_map,
        "area_ambiguous_skipped": area_ambig,
        "go_map": go_map,
        "go_ambiguous_skipped": go_ambig,
        "go_id": {str(k): v for k, v in go_id.items()},
    }
    return area_map, {k: tuple(v) for k, v in go_id.items()}, go_map, atlas_pref, extract


def mid_num(mid: str):
    parts = mid.split(":", 1)
    if len(parts) == 2 and parts[1].isdigit():
        return int(parts[1])
    return None


def candidate_for_marker(m, area_map, go_id, go_map, atlas_pref):
    n = m.get("n") or m.get("name") or {}
    en = n.get("en") or ""
    pref = m["id"].split(":", 1)[0]
    oid = mid_num(m["id"])
    cand, src = None, None
    if en in atlas_pref:
        cand, src = atlas_pref[en], "atlas-data"
    if pref in PLACE_PREFIX or m.get("c") in PLACE_CAT:
        if src != "atlas-data" and en in area_map:
            cand, src = area_map[en], "areatable"
        elif pref == "poi" and en in go_map and src != "atlas-data":
            cand, src = go_map[en], "gameobjects-name"
    if pref in OBJ_PREFIX:
        if oid is not None and oid in go_id and go_id[oid][1]:
            go_en_n, go_fr_n = go_id[oid]
            if not en or norm(go_en_n) == norm(en) or not go_en_n:
                cand, src = go_fr_n, "gameobjects-id"
        elif en in go_map:
            cand, src = go_map[en], "gameobjects-name"
    return cand, src


def apply_markers(path: Path, area_map, go_id, go_map, atlas_pref, rehash: bool):
    data = json.loads(path.read_text(encoding="utf-8"))
    stats = Counter()
    examples = defaultdict(list)
    changed = 0
    for m in data["markers"]:
        key = "name" if "name" in m else "n"
        n = dict(m.get(key) or {})
        # search index uses n; pipeline source uses name. Never invent a second key.
        if "n" in m and "name" in m:
            # tolerate a previous mistaken extra key, but prefer name
            key = "name"
            n = dict(m.get("name") or {})
            if not n.get("fr") and (m.get("n") or {}).get("fr"):
                n["fr"] = m["n"]["fr"]
            m.pop("n", None)
        en = n.get("en") or ""
        fr = n.get("fr")
        pref = m["id"].split(":", 1)[0]
        # candidate_for_marker reads m["n"] on the public index
        if "n" not in m and key == "name":
            proxy = dict(m)
            proxy["n"] = n
            cand, src = candidate_for_marker(proxy, area_map, go_id, go_map, atlas_pref)
        else:
            cand, src = candidate_for_marker(m, area_map, go_id, go_map, atlas_pref)
        if fr:
            if fr != en:
                stats["already_distinct_fr"] += 1
            else:
                stats["already_fr_eq_en"] += 1
            if cand and cand != fr:
                stats["kept_existing_fr"] += 1
                if len(examples["kept_existing_fr"]) < 8:
                    examples["kept_existing_fr"].append({"id": m["id"], "en": en, "kept": fr, "not_applied": cand, "src": src})
            m[key] = n
            continue
        if cand:
            n["fr"] = cand
            m[key] = n
            changed += 1
            if cand != en:
                stats["new_distinct_fr"] += 1
                examples["new_distinct_fr"].append({"id": m["id"], "en": en, "fr": cand, "src": src})
            else:
                stats["new_fr_eq_en"] += 1
        else:
            stats["left_no_fr"] += 1
            stats[f"left_{pref}"] += 1
    if changed:
        if rehash:
            payload = data["markers"]
            data["hash"] = hashlib.sha256(
                json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()
            ).hexdigest()
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return stats, examples, changed, len(data["markers"])


def apply_carte(go_id, go_map):
    stats = Counter()
    examples = []
    files_changed = []
    for pdir in sorted((WIKI / "assets/carte").iterdir()):
        f = pdir / "donnees.json"
        if not f.exists():
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        dirty = False
        for p in data.get("pins") or []:
            k = p.get("k")
            name = p.get("n") or ""
            pid = p.get("id")
            if k not in OBJ_KIND:
                stats["pins_other"] += 1
                continue
            cand = None
            src = None
            if isinstance(pid, int) and pid in go_id and go_id[pid][1]:
                en, fr = go_id[pid]
                if not name or norm(en) == norm(name) or not en:
                    cand, src = fr, "gameobjects-id"
                else:
                    stats["object_id_en_mismatch"] += 1
            if not cand and name in go_map:
                cand, src = go_map[name], "gameobjects-name"
            if cand:
                if p.get("n_fr") != cand:
                    p["n_fr"] = cand
                    dirty = True
                if cand != name:
                    stats["carte_new_distinct_fr"] += 1
                    if len(examples) < 8:
                        examples.append({"map": pdir.name, "id": pid, "en": name, "fr": cand, "src": src})
                else:
                    stats["carte_fr_eq_en"] += 1
            else:
                stats["carte_left_no_fr"] += 1
        if dirty:
            f.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            files_changed.append(str(f.relative_to(ROOT)))
    return stats, examples, files_changed


def bump_token():
    """Replace the live cache token 491e06 → 491e07 in wiki + tests (not historical deploy packages)."""
    skip_parts = {"deploy", ".git", "__pycache__", "node_modules"}
    exts = {".html", ".js", ".mjs", ".css", ".json", ".py", ".md", ".txt"}
    nfiles = 0
    nbytes = 0
    for base in (WIKI, ROOT / "tests"):
        for p in base.rglob("*"):
            if not p.is_file():
                continue
            if any(part in skip_parts for part in p.parts):
                continue
            if p.suffix.lower() not in exts:
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if TOKEN_OLD not in text and "wk-map.js?v=49mm2" not in text:
                continue
            new = text.replace(TOKEN_OLD, TOKEN_NEW)
            new = new.replace("wk-map.js?v=49mm2", f"wk-map.js?v={TOKEN_NEW}")
            if new == text:
                continue
            p.write_text(new, encoding="utf-8")
            nfiles += 1
            nbytes += p.stat().st_size
    # data-map cache bust for zone maps (donnees.json may have gained n_fr)
    nmap = 0
    for p in WIKI.rglob("index.html"):
        text = p.read_text(encoding="utf-8")
        new = re.sub(r'(data-map="[^"]+donnees\.json)\?v=43"', rf'\1?v={TOKEN_NEW}"', text)
        if new != text:
            p.write_text(new, encoding="utf-8")
            nmap += 1
    return nfiles, nmap


def main():
    area_map, go_id, go_map, atlas_pref, extract = build_maps()
    EXTRACT.parent.mkdir(parents=True, exist_ok=True)
    EXTRACT.write_text(json.dumps(extract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    s_stats, s_ex, s_ch, s_tot = apply_markers(SEARCH, area_map, go_id, go_map, atlas_pref, rehash=False)
    m_stats, m_ex, m_ch, m_tot = apply_markers(MARKERS, area_map, go_id, go_map, atlas_pref, rehash=True)
    c_stats, c_ex, c_files = apply_carte(go_id, go_map)
    nfiles, nmap = bump_token()

    # leftover English examples
    search = json.loads(SEARCH.read_text(encoding="utf-8"))
    left_ex = defaultdict(list)
    for m in search["markers"]:
        n = m.get("n") or {}
        if n.get("fr"):
            continue
        pref = m["id"].split(":", 1)[0]
        cat = m.get("c") or pref
        if len(left_ex[cat]) < 3:
            left_ex[cat].append({"id": m["id"], "en": n.get("en")})

    counts = {
        "token": TOKEN_NEW,
        "search_markers_total": s_tot,
        "search": dict(s_stats),
        "search_examples": {k: v for k, v in s_ex.items()},
        "pipeline_markers_changed": m_ch,
        "pipeline_markers": dict(m_stats),
        "carte": dict(c_stats),
        "carte_examples": c_ex,
        "carte_files": c_files,
        "left_untranslated_examples": {k: v for k, v in left_ex.items()},
        "already_english_before": {
            "note": "Filter chrome (legend, categories, zone-map fieldset) was already French on FR pages. Entity names in lists/pins were English when name.fr / n_fr was missing.",
            "examples_still_english": {k: v for k, v in left_ex.items()},
        },
        "token_files": nfiles,
        "data_map_html": nmap,
    }
    COUNTS.write_text(json.dumps(counts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
