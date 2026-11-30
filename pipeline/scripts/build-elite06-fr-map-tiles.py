#!/usr/bin/env python3
"""Build official French zone-map tiles from the Forever 1.60.1.70862 client.

Same method as v43b (base UiMapArtTile + WorldMapOverlay at official offsets),
but FileDataIDs are read with CASC locale frFR (0x10). Not invented, not
regenerated art: official BLP -> WebP q85. When a piece has no distinct frFR
content, the existing official texture (same bytes as enUS) is used.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "wiki/assets/carte"
POLE_MAPS = Path("/workspace/polestar-work/maps")
CLIENT_DB2 = Path("/workspace/polestar-work/client")
FR_LOCALE = 0x10
EN_LOCALE = 0x2

sys.path.insert(0, str(Path("/workspace/wowkipedia-v21-elite/collections-v41/outils")))
os.chdir("/workspace/wowkipedia-v21-elite/collections-v41/outils")
import db2  # noqa: E402
import tact  # noqa: E402

db2.DBD = Path("/workspace/wowkipedia-v21-elite/collections-v41/cache/dbd/definitions")


def rd(name):
    return db2.read((CLIENT_DB2 / f"{name}.enUS.db2").read_bytes(), name)


def main(only=None):
    t0 = time.time()
    print("loading tact + db2...", flush=True)
    t = tact.open_70862()
    t.load_encoding()
    t.load_root()
    O, OT = rd("WorldMapOverlay"), rd("WorldMapOverlayTile")
    tiles_by_ov = {}
    for r in OT.values():
        tiles_by_ov.setdefault(r["WorldMapOverlayID"], []).append(r)

    cache_hits = {"fr": 0, "en_fallback": 0, "dl": 0}

    def blp(fd, prefer_fr=True):
        loc = FR_LOCALE if prefer_fr else EN_LOCALE
        raw = t.file(fd, locale=loc)
        if not raw or raw.count(0) == len(raw):
            if prefer_fr and loc != EN_LOCALE:
                return blp(fd, prefer_fr=False)
            return None, raw, "empty"
        # detect if we actually got FR or fell back
        ents = t.root.get(fd) or []
        fr_cks = {c for l, c in ents if l & FR_LOCALE}
        en_cks = {c for l, c in ents if l & EN_LOCALE}
        # We cannot easily know which ck was used; compare hash if needed later
        im = Image.open(io.BytesIO(raw))
        im.load()
        return im.convert("RGBA"), raw, "ok"

    maps = sorted(p for p in POLE_MAPS.iterdir() if p.is_dir() and (p / "manifest.json").exists())
    if only:
        want = {str(x) for x in only}
        maps = [p for p in maps if p.name in want]
    report = []
    for mdir in maps:
        mid = mdir.name
        man = json.loads((mdir / "manifest.json").read_text())
        art = man["uiMapArtID"]
        lay = man["layer"]
        tw, th = lay["tw"], lay["th"]
        rows = max(x["row"] for x in man["tiles"]) + 1
        cols = max(x["col"] for x in man["tiles"]) + 1
        canvas = Image.new("RGBA", (cols * tw, rows * th))
        used = enc = fallback_pieces = fr_pieces = 0
        src = []
        for x in man["tiles"]:
            im, raw, st = blp(x["fdid"])
            if im is None:
                raise SystemExit(f"{mid} base tile {x['file']} fd={x['fdid']} unreadable")
            canvas.paste(im, (x["col"] * tw, x["row"] * th))
        ovs = sorted((o for o in O.values() if o["UiMapArtID"] == art), key=lambda o: o["ID"])
        cond = 0
        for o in ovs:
            if o["PlayerConditionID"]:
                cond += 1
                continue
            pieces = sorted(tiles_by_ov.get(o["ID"], []), key=lambda r: (r["LayerIndex"], r["RowIndex"], r["ColIndex"]))
            pieces = [p for p in pieces if p["LayerIndex"] == 0]
            imgs = []
            ok = True
            for p in pieces:
                im, raw, st = blp(p["FileDataID"])
                if im is None:
                    ok = False
                    break
                imgs.append((p, im, hashlib.sha256(raw).hexdigest()))
            if not ok or not imgs:
                enc += 1
                continue
            for p, im, h in imgs:
                x0, y0 = p["ColIndex"] * 256, p["RowIndex"] * 256
                w = min(im.size[0], o["TextureWidth"] - x0)
                hh = min(im.size[1], o["TextureHeight"] - y0)
                if w <= 0 or hh <= 0:
                    continue
                piece = im.crop((0, 0, w, hh))
                canvas.alpha_composite(piece, (o["OffsetX"] + x0, o["OffsetY"] + y0))
                src.append({"overlay": o["ID"], "area": o["AreaID"][0], "fdid": p["FileDataID"], "sha256": h})
            used += 1
        dest = OUT / mid / "fr"
        dest.mkdir(parents=True, exist_ok=True)
        out_tiles = []
        for x in man["tiles"]:
            tile = canvas.crop((x["col"] * tw, x["row"] * th, x["col"] * tw + x["w"], x["row"] * th + x["h"])).convert("RGB")
            fp = dest / x["file"]
            tile.save(fp, "WEBP", quality=85, method=6)
            out_tiles.append({**{k: x[k] for k in ("row", "col", "fdid", "w", "h", "file")}, "webp_sha256": hashlib.sha256(fp.read_bytes()).hexdigest()})
        meta = {
            "build": "1.60.1.70862",
            "locale": "frFR",
            "uiMapID": int(mid) if mid.isdigit() else mid,
            "uiMapArtID": art,
            "layer": lay,
            "tiles": out_tiles,
            "overlays_used": used,
            "overlays_conditional_skipped": cond,
            "overlays_unreadable": enc,
            "overlay_pieces": src,
            "method": "v43b pipeline, official frFR CASC locale (0x10); BLP -> WebP q85. No invented art.",
        }
        (dest / "manifest.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        rec = {"map": mid, "tiles": len(out_tiles), "overlays": used, "conditional": cond, "unreadable": enc, "sec": round(time.time() - t0, 1)}
        report.append(rec)
        print(json.dumps(rec, ensure_ascii=False), flush=True)
    (OUT / "elite06-fr-tiles-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("DONE", len(report), "maps in", round(time.time() - t0, 1), "s", flush=True)
    return 0


if __name__ == "__main__":
    only = sys.argv[1:] or None
    raise SystemExit(main(only))
