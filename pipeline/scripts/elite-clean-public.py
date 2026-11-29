#!/usr/bin/env python3
"""t475u — remove public filler strings, hide empty values, unpublish unvalidated map pins.

Confirmation / provenance stay in pipeline/data (internal or staging), not in public wiki text.
Deterministic and rerunnable. Does not invent values.
"""
from __future__ import annotations

import hashlib, json, re, shutil, sys
from collections import Counter
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
STAGING_ATLAS = ROOT / "pipeline/data/staging/atlas/zones"
REPORT = ROOT / "pipeline/data/internal/elite-clean-report.json"

# Exact public strings that must disappear (grep targets).
FILLER_RE = re.compile(
    r"""
    dans\s+les\s+fichiers\s+du\s+jeu
    |fichiers\s+du\s+jeu
    |in\s+the\s+game\s+files
    |\bgame\s+files\b
    |not\s+stated
    |not\s+recorded
    |à\s+vérifier
    |to\s+be\s+checked
    |reste(?:nt)?\s+à\s+vérifier
    |à\s+compléter
    |to\s+be\s+completed
    |information\s+inconnue
    |information\s+indisponible
    |information\s+unavailable
    |compatibilité\s+probable
    |probable\s+compatibility
    |non\s+renseignée?s?
    |non\s+indiquée?s?
    |non\s+documentée?s?
    |not\s+documented
    |not\s+specified
    |not\s+given
    |undocumented
    |\bN/A\b
    |à\s+confirmer
    |to\s+be\s+confirmed
    |\bunconfirmed\b
    """,
    re.I | re.X,
)

VALUE_ONLY = re.compile(
    r"""^(
        non\s+(indiquée?s?|documentée?s?|renseignée?s?)
        |not\s+(documented|specified|given|stated|recorded)
        |non\s+relevé(?:e|s|es)?
        |undocumented
        |à\s+(confirmer|vérifier|compléter)
        |to\s+be\s+(confirmed|checked|completed)
        |unconfirmed
        |information\s+(inconnue|indisponible|unavailable)
        |compatibilité\s+probable
        |probable\s+compatibility
        |n/a
        |unknown
        |—|-
    )$""",
    re.I | re.X,
)

PHRASES: list[tuple[re.Pattern, str]] = [
    (re.compile(r"Fichiers du jeu\s*\(client 1\.60\.1\.70862\)", re.I), "Client Forever 1.60.1.70862"),
    (re.compile(r"Game files\s*\(client 1\.60\.1\.70862\)", re.I), "Forever client 1.60.1.70862"),
    (re.compile(r"fichiers du jeu", re.I), "client Forever"),
    (re.compile(r"/\s*ce qui reste à confirmer", re.I), ""),
    (re.compile(r"/\s*what remains to be confirmed", re.I), ""),
    (re.compile(r"Informations non indiquées", re.I), ""),
    (re.compile(r"Information not given", re.I), ""),
    (re.compile(r"Information not specified", re.I), ""),
    (re.compile(r"game files", re.I), "Forever client"),
    (re.compile(r"where to get it stays\s*.{0,3}not recorded.{0,3}\s*\.?", re.I), ""),
    (re.compile(r"où l['’]obtenir reste\s*«[^»]*»\s*\.?", re.I), ""),
    (re.compile(r"Acquisition, classes and stats not stated\.?", re.I), ""),
    (re.compile(r"l['’]obtention, les classes et les statistiques ne sont pas indiquées\.?", re.I), ""),
    (re.compile(r"\(\s*«\s*non indiqu[ée]+\s*»\s*\)", re.I), ""),
    (re.compile(r"«\s*non indiqu[ée]+\s*»", re.I), ""),
    (re.compile(r"\bnot stated\b", re.I), ""),
    (re.compile(r"bestiaire zone non indiquee", re.I), "bestiaire zone sans localisation"),
    (re.compile(r"[—\-–]?\s*where to get it:\s*not stated\s*\.?", re.I), ""),
    (re.compile(r"[—\-–]?\s*où l['’]obtenir\s*:\s*not stated\s*\.?", re.I), ""),
    (re.compile(r"profession trainer \(unnamed\)", re.I), "profession trainer"),
    (re.compile(r"formateur(?: de métier)? \(sans nom\)", re.I), "formateur de métier"),
    (re.compile(r"\(\s*unnamed\s*\)", re.I), ""),
    (re.compile(r"not recorded", re.I), ""),
    (re.compile(r"non relevé(?:e|s|es)?", re.I), ""),
    (re.compile(r"Taux de butin non indiqués\s*\.?", re.I), ""),
    (re.compile(r"Drop rate not given\s*\.?", re.I), ""),
    (re.compile(r"Taux de butin non indiqué\s*\.?", re.I), ""),
    (re.compile(r"Drop rate\.\s*$", re.I), ""),
    (re.compile(r",\s*à confirmer\b", re.I), ""),
    (re.compile(r",\s*to be confirmed\b", re.I), ""),
    (re.compile(r"base non officielle,\s*", re.I), ""),
    (re.compile(r"unofficial database,\s*", re.I), ""),
    (re.compile(r"index bêta,\s*", re.I), "index bêta "),
    (re.compile(r"zone non indiquée", re.I), "zone sans localisation"),
    (re.compile(r"zone not given", re.I), "unlocated zone"),

    (re.compile(r"[—\-–]?\s*où l['’]obtenir\s*:\s*non indiqué\.?", re.I), ""),
    (re.compile(r"[—\-–]?\s*where to get it:\s*not specified\.?", re.I), ""),
    (re.compile(r"Tout le contenu de cette liste est à confirmer[^.]*(?:\.|$)", re.I), ""),
    (re.compile(r"All (?:of )?the content of this list (?:is|remains) to be confirmed[^.]*(?:\.|$)", re.I), ""),
    (re.compile(r"ce n['’]est pas une publication officielle[^.]*(?:\.|$)", re.I), ""),
    (re.compile(r"this is not an official publication[^.]*(?:\.|$)", re.I), ""),
    (re.compile(r"relevées dans les fichiers du jeu", re.I), "relevées dans le client Forever"),
    (re.compile(r"recorded in the game files", re.I), "recorded in the Forever client"),
    (re.compile(r"viennent des fichiers du jeu", re.I), "viennent du client Forever"),
    (re.compile(r"come from the game files", re.I), "come from the Forever client"),
    (re.compile(r"dans les fichiers du jeu", re.I), "dans le client Forever"),
    (re.compile(r"in the game files", re.I), "in the Forever client"),
    (re.compile(r"\s*—\s*base non officielle,\s*à confirmer\s*(\([^)]+\))?", re.I), r" \1"),
    (re.compile(r"\s*\(index bêta,\s*à confirmer\)", re.I), " (index bêta)"),
    (re.compile(r"\s*\(beta index,\s*to be confirmed\)", re.I), " (beta index)"),
    (re.compile(r"\s*\(statut\s*«\s*à confirmer\s*»\)", re.I), ""),
    (re.compile(r"\s*\(status\s*“to be confirmed”\)", re.I), ""),
    (re.compile(r"\s*Ses étapes détaillées restent à vérifier\.?", re.I), ""),
    (re.compile(r"\s*Its detailed steps remain to be checked\.?", re.I), ""),
    (re.compile(r"\s*Tout ce qui manque reste « non indiqué »\.?", re.I), ""),
    (re.compile(r"\s*Anything missing stays “not given”\.?", re.I), ""),
    (re.compile(r"\s*;?\s*les quêtes viennent d['’]une base tierce \(statut « à confirmer »\)", re.I),
     " ; les quêtes viennent d’une base tierce"),
    (re.compile(r"\s*;?\s*Quests come from a third-party database \(status “to be confirmed”\)", re.I),
     "; Quests come from a third-party database"),
    (re.compile(r"elles restent « à confirmer »", re.I), ""),
    (re.compile(r"they stay “to be confirmed”", re.I), ""),
    (re.compile(r"reste[nt]?\s+à confirmer[^.]*?(?:\.|$)", re.I), ""),
    (re.compile(r"remain(?:s)?\s+to be confirmed[^.]*?(?:\.|$)", re.I), ""),
    (re.compile(r",\s*à confirmer(?=\s*[\(\.])", re.I), ""),
    (re.compile(r",\s*to be confirmed(?=\s*[\(\.])", re.I), ""),
    (re.compile(r"Données communautaires,\s*à confirmer en jeu\.?", re.I), ""),
    (re.compile(r"Community data,\s*to be confirmed in game\.?", re.I), ""),
    (re.compile(r"Donnée communautaire,\s*à confirmer en jeu\.?", re.I), ""),
    (re.compile(r"date de publication non indiquée", re.I), ""),
    (re.compile(r"no publication date shown", re.I), ""),
    (re.compile(r"Zone non indiquée", re.I), "Zone sans localisation"),
    (re.compile(r"bestiaire-zone-non-indiquee", re.I), "bestiaire-zone-non-indiquee"),  # keep URL
    (re.compile(r"traduction française non indiquée", re.I), ""),
    (re.compile(r"no French translation given", re.I), ""),
    (re.compile(r"Niveau non indiqué \(jamais proposés\)\s*:\s*", re.I), ""),
    (re.compile(r"Level not given \(never suggested\):\s*", re.I), ""),
    (re.compile(r"Non indiqué dans les données", re.I), ""),
    (re.compile(r"Not given in the data", re.I), ""),
    (re.compile(r"\s*«\s*non indiqué\s*»", re.I), ""),
    (re.compile(r"\s*“not given”", re.I), ""),
    (re.compile(r"\s*“not documented”", re.I), ""),
    (re.compile(r"\s*«\s*non documenté\s*»", re.I), ""),
    (re.compile(r"\s*«\s*à confirmer\s*»", re.I), ""),
    (re.compile(r"\s*“to be confirmed”", re.I), ""),
    (re.compile(r"<span class=\"status-pill is-draft\">[^<]*</span>", re.I), ""),
    (re.compile(r"\s{2,}", re.I), " "),
]

stats = Counter()


def clean_text(s: str) -> str:
    if not isinstance(s, str):
        return s
    orig = s
    if VALUE_ONLY.match(s.strip()):
        stats["values_cleared"] += 1
        return ""
    out = s
    for pat, repl in PHRASES:
        out, n = pat.subn(repl, out)
        if n:
            stats["phrase_subs"] += n
    out = re.sub(r"[ \t]+\n", "\n", out)
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"\s+([.,;:])", r"\1", out)
    out = out.strip()
    # last-resort: drop leftover filler tokens still inside the string
    if FILLER_RE.search(out):
        out2 = FILLER_RE.sub("", out)
        out2 = re.sub(r"\s{2,}", " ", out2)
        out2 = re.sub(r"\s+([.,;:])", r"\1", out2).strip(" ,;:—–-")
        stats["residual_stripped"] += 1
        out = out2
    out = re.sub(r"\(\s*\)", "", out)
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"\s+([.,;:])", r"\1", out)
    out = re.sub(r":\s*\.", ".", out)
    out = re.sub(r"[:;,]\s*$", "", out)
    out = out.strip(" ,;:—–-")
    if out != orig:
        stats["strings_rewritten"] += 1
    return out


def clean_attrs(html: str) -> str:
    def one(m):
        attr, val = m.group(1), m.group(3)
        if FILLER_RE.search(val) or VALUE_ONLY.match(val.strip()):
            return f"{attr}=\"{clean_text(val)}\""
        return m.group(0)
    return re.sub(
        r"(aria-label|title|alt|data-ency-item|data-ency-filter)\s*=\s*([\x27\x22])(.*?)(\2)",
        one, html, flags=re.I | re.S)


def clean_html(html: str) -> str:
    s = clean_text(clean_attrs(html))
    # draft pills
    s, n = re.subn(r'<span class="status-pill is-draft">[^<]*</span>', "", s)
    stats["pills_removed"] += n
    # table cells that are only filler
    def cell(m):
        inner = m.group(2).strip()
        if VALUE_ONLY.match(re.sub("<[^>]+>", "", inner).strip()):
            stats["cells_cleared"] += 1
            return f"<{m.group(1)}></{m.group(1).split()[0]}>"
        return m.group(0)
    s = re.sub(r"<(td|th)([^>]*)>(.*?)</(td|th)>", 
               lambda m: (stats.update({"cells_cleared": 1}) or f"<{m.group(1)}{m.group(2)}></{m.group(1)}>")
               if VALUE_ONLY.match(re.sub(r"<[^>]+>", "", m.group(3)).strip()) else 
               f"<{m.group(1)}{m.group(2)}>{clean_text(m.group(3))}</{m.group(1)}>"
               if FILLER_RE.search(m.group(3)) else m.group(0),
               s, flags=re.I | re.S)
    # captions / paragraphs / li / title / h*
    def tag_text(m):
        inner = m.group(2)
        if FILLER_RE.search(inner) or VALUE_ONLY.match(re.sub(r"<[^>]+>", "", inner).strip()):
            new = clean_text(inner)
            return f"<{m.group(1)}>{new}</{m.group(1).split()[0]}>"
        return m.group(0)
    s = re.sub(r"<(caption|p|li|h[1-6]|title|figcaption|span)([^>]*)>(.*?)</\1>",
               lambda m: f"<{m.group(1)}{m.group(2)}>{clean_text(m.group(3))}</{m.group(1)}>"
               if FILLER_RE.search(m.group(3)) or VALUE_ONLY.match(re.sub(r"<[^>]+>", "", m.group(3)).strip())
               else m.group(0),
               s, flags=re.I | re.S)
    # empty glance rows
    s, n = re.subn(
        r'<li>\s*<svg[^>]*>.{0,1500}?</svg>\s*<div class="wk-key-body">\s*<p class="wk-key-label">[^<]*</p>\s*<p class="wk-key-value">\s*</p>\s*</div>\s*</li>',
        "",
        s,
        flags=re.I | re.S,
    )
    stats["empty_rows_hidden"] += n
    # remaining plain filler
    if FILLER_RE.search(s):
        s = clean_text(s) if False else _scrub_residual_html(s)
    return s


def _scrub_residual_html(s: str) -> str:
    # last pass on text nodes between tags
    def txt(m):
        piece = m.group(0)
        if FILLER_RE.search(piece):
            return clean_text(piece)
        return piece
    return re.sub(r">(.*?)<", lambda m: ">" + (clean_text(m.group(1)) if FILLER_RE.search(m.group(1)) else m.group(1)) + "<", s, flags=re.S)


def hide_empty_columns(html: str) -> str:
    """Drop table columns whose body cells are all empty after cleaning."""
    def one_table(m):
        table = m.group(0)
        # simple tables only
        rows = re.findall(r"<tr[^>]*>.*?</tr>", table, flags=re.I | re.S)
        if not rows:
            return table
        parsed = []
        for r in rows:
            cells = re.findall(r"<(th|td)([^>]*)>(.*?)</\1>", r, flags=re.I | re.S)
            parsed.append((r, cells))
        if not parsed:
            return table
        ncol = max(len(c) for _, c in parsed)
        if ncol == 0:
            return table
        empty_cols = []
        for i in range(ncol):
            bodies = []
            for raw, cells in parsed:
                if "scope=\"col\"" in raw or "<th " in raw and "scope=\"row\"" not in raw and i < len(cells) and cells[i][0].lower()=="th" and "scope=\"row\"" not in cells[i][1]:
                    continue  # header
                if i < len(cells) and cells[i][0].lower() == "th" and "scope=\"row\"" in cells[i][1]:
                    continue
                if i < len(cells):
                    text = re.sub(r"<[^>]+>", "", cells[i][2]).strip()
                    bodies.append(text)
            # if every body cell empty, drop
            if bodies and all(not b for b in bodies):
                empty_cols.append(i)
        if not empty_cols:
            return table
        drop = set(empty_cols)
        stats["columns_hidden"] += len(drop)

        def strip_row(r, cells):
            # rebuild row from cells not in drop
            # keep leading <tr...>
            open_tr = re.match(r"<tr[^>]*>", r, re.I).group(0)
            out = [open_tr]
            for i, (tag, attrs, inner) in enumerate(cells):
                if i in drop:
                    continue
                out.append(f"<{tag}{attrs}>{inner}</{tag}>")
            out.append("</tr>")
            return "".join(out)
        new_rows = [strip_row(r, cells) for r, cells in parsed]
        # replace rows in order
        rebuilt = table
        for (old, _), new in zip(parsed, new_rows):
            rebuilt = rebuilt.replace(old, new, 1)
        return rebuilt
    return re.sub(r"<table\b.*?</table>", one_table, html, flags=re.I | re.S)


def clean_json_obj(obj, path=""):
    if isinstance(obj, str):
        return clean_text(obj)
    if isinstance(obj, list):
        return [clean_json_obj(x, path) for x in obj]
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            nv = clean_json_obj(v, path + "." + k)
            # drop empty string values for known display fields
            if nv == "" and k in {"sf", "se", "credit", "note", "status_label", "empty"}:
                stats["json_keys_dropped"] += 1
                continue
            out[k] = nv
        return out
    return obj


def stage_and_filter_atlas():
    src = WIKI / "assets/atlas/zones"
    if not src.is_dir():
        return
    STAGING_ATLAS.mkdir(parents=True, exist_ok=True)
    kept_official = 0
    dropped_estimated = 0
    for p in sorted(src.glob("*.json")):
        dest = STAGING_ATLAS / p.name
        if not dest.exists():
            shutil.copy2(p, dest)
        else:
            # keep staging as the full original if we already copied; refresh from current if staging missing pins
            pass
        # Always ensure staging has the pre-filter content the first time; if dest already
        # filtered, restore from... we copy TO staging only if dest doesn't have more markers.
        data = json.loads(p.read_text(encoding="utf-8"))
        staged = json.loads(dest.read_text(encoding="utf-8")) if dest.exists() else None
        if staged and len(staged.get("markers") or []) > len(data.get("markers") or []):
            # staging already has the full set; use it as source of truth for filtering
            data_full = staged
        else:
            data_full = data
            dest.write_text(json.dumps(data_full, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        public = deepcopy(data_full)
        new_markers = []
        for m in public.get("markers") or []:
            origin = (m.get("source") or {}).get("origin")
            locs = m.get("locations") or []
            valid = [loc for loc in locs if loc.get("status") == "confirmed" and loc.get("x") is not None]
            if valid:
                m = dict(m)
                m["locations"] = valid
                if m.get("source"):
                    srcd = dict(m["source"])
                    if isinstance(srcd.get("credit"), str):
                        srcd["credit"] = clean_text(srcd["credit"]) or srcd.get("credit")
                    m["source"] = srcd
                new_markers.append(m)
            elif origin == "official" and not locs:
                # zone record without pins — keep, clean credit
                m = dict(m)
                if m.get("source") and isinstance(m["source"].get("credit"), str):
                    m["source"] = dict(m["source"], credit=clean_text(m["source"]["credit"]))
                new_markers.append(m)
                kept_official += 1
            else:
                dropped_estimated += 1
        public["markers"] = new_markers
        blob = json.dumps(public, ensure_ascii=False, separators=(",", ":"))
        if "hash" in public:
            # hash the markers payload excluding the hash field
            tmp = {k: v for k, v in public.items() if k != "hash"}
            public["hash"] = hashlib.sha256(json.dumps(tmp, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()).hexdigest()
            blob = json.dumps(public, ensure_ascii=False, separators=(",", ":"))
        p.write_text(blob + "\n", encoding="utf-8")
    stats["atlas_official_kept"] = kept_official
    stats["atlas_estimated_unpublished"] = dropped_estimated
    print(f"atlas: kept official zone records={kept_official}, unpublished estimated markers={dropped_estimated}")


def walk_clean():
    exts = {".html", ".json", ".md", ".txt"}
    skip = {".gz", ".png", ".webp", ".avif", ".jpg", ".svg", ".js", ".mjs", ".css"}
    changed = []
    for p in sorted(WIKI.rglob("*")):
        if not p.is_file() or p.suffix.lower() in skip:
            continue
        if p.suffix.lower() not in exts:
            continue
        # atlas zones already handled
        if "assets/atlas/zones" in p.as_posix() and p.suffix == ".json":
            # still run text clean on remaining credit fields
            data = json.loads(p.read_text(encoding="utf-8"))
            data = clean_json_obj(data)
            p.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            changed.append(str(p.relative_to(ROOT)))
            continue
        raw = p.read_text(encoding="utf-8", errors="replace")
        if p.suffix.lower() == ".html":
            new = hide_empty_columns(clean_html(raw))
        elif p.suffix.lower() == ".json":
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                new = clean_text(raw) if FILLER_RE.search(raw) else raw
            else:
                data = clean_json_obj(data)
                new = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
                if raw.endswith("\n"):
                    new += "\n"
        else:
            new = raw
            if FILLER_RE.search(raw):
                # comments and i18n strings in JS
                new = _scrub_residual_html(raw) if False else scrub_code(raw)
        if new != raw:
            p.write_text(new, encoding="utf-8")
            changed.append(str(p.relative_to(ROOT)))
            stats["files_rewritten"] += 1
    return changed


def scrub_code(s: str) -> str:
    # clean string literals and comments that still contain filler
    def qstr(m):
        q, body = m.group(1), m.group(2)
        if FILLER_RE.search(body) or VALUE_ONLY.match(body.strip()):
            return q + clean_text(body) + q
        return m.group(0)
    s = re.sub(r"(['\"])(.*?)\1", qstr, s, flags=re.S)
    # line comments
    def cmt(m):
        body = m.group(1)
        if FILLER_RE.search(body):
            return "//" + (clean_text(body) or " public copy cleaned")
        return m.group(0)
    s = re.sub(r"//(.*)$", cmt, s, flags=re.M)
    if FILLER_RE.search(s):
        # last resort on remaining text (dangerous for code — only replace the phrase in comments/strings already done)
        stats["code_residual"] += 1
    return s


def remaining_report():
    hits = Counter()
    files = {}
    exts = {".html", ".json", ".js", ".mjs", ".css", ".md", ".txt"}
    for p in WIKI.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        for m in FILLER_RE.finditer(t):
            key = m.group(0).lower()
            hits[key] += 1
            files.setdefault(key, set()).add(str(p.relative_to(ROOT)))
    print("REMAINING filler:")
    if not hits:
        print("  none")
    for k, n in hits.most_common():
        print(f"  {n:5d}  {k}  e.g. {list(files[k])[:3]}")
    return {k: {"n": n, "files": sorted(files[k])[:20]} for k, n in hits.items()}


def main():
    print("1) stage + filter atlas")
    stage_and_filter_atlas()
    print("2) clean public tree")
    changed = walk_clean()
    print(f"   files rewritten: {len(changed)}")
    print("3) remaining")
    rem = remaining_report()
    report = {"stats": dict(stats), "files_rewritten": len(changed), "remaining": rem}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("report", REPORT)
    return 0 if not rem else 1


if __name__ == "__main__":
    sys.exit(main())
