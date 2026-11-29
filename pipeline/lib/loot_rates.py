"""Drop-rate display rules (t476u / t477u / t478u).

Never invent or estimate a rate. Unknown -> None (never 0% as a placeholder).
A Forever official probability, when present, is displayed as-is (no ≈) and
takes precedence over other versions. Otherwise the displayed value is the
average of rates actually found (weighted by sample size when every contributing
rate has one), marked approximate with '≈'. Raw rates stay in provenance.
"""
from __future__ import annotations

from typing import Any

FOREVER_OFFICIAL = "forever-official"


def _as_pct(value: Any) -> float | None:
    if value is None or value is False:
        return None
    if isinstance(value, str):
        s = value.strip().replace("%", "").replace(",", ".")
        if not s:
            return None
        try:
            value = float(s)
        except ValueError:
            return None
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    if n < 0:
        return None
    # Values in 0–1 inclusive are treated as fractions, except 0 and 1 which are already percent-or-empty.
    # A rate of 1 meaning 1% is more common than 100% in loot tables; keep 0–1 as percent if >1 exist in set.
    return n


def normalize_percent(value: Any, *, unit: str | None = None) -> float | None:
    """Return a percentage in [0, 100], or None if missing/unusable. 0 is only kept if explicitly given."""
    if value is None or value is False or value == "":
        return None
    if isinstance(value, str) and value.strip() in {"", "—", "-", "n/a", "N/A"}:
        return None
    raw = _as_pct(value)
    if raw is None:
        return None
    if unit == "fraction" or (unit is None and 0 < raw <= 1):
        raw = raw * 100.0
    if raw > 100:
        return None
    return raw


def round_sensible(pct: float) -> float:
    if pct <= 0:
        return 0.0
    if pct < 0.1:
        return round(pct, 2)
    if pct < 1:
        return round(pct, 1)
    if abs(pct - round(pct)) < 0.05:
        return float(round(pct))
    return round(pct, 1)


def format_rate(pct: float | None, *, approx: bool) -> str | None:
    if pct is None:
        return None
    shown = round_sensible(pct)
    if shown == int(shown):
        body = f"{int(shown)} %"
    else:
        body = f"{shown} %".replace(".", ",") if False else f"{shown} %"
    # Use a regular space and %; typography can style it.
    body = body.replace(".", ",") if False else body  # keep ASCII period for consistency with existing EN/FR mix
    return f"≈ {body}" if approx else body


def _origin_label(origin: str | None) -> str:
    key = (origin or "").strip().lower()
    labels = {
        FOREVER_OFFICIAL: "Forever",
        "forever": "Forever",
        "classic": "Classic",
        "wowhead-classic": "Classic",
        "atlasloot": "AtlasLoot",
        "atlasloot-classic": "Classic",
        "questie": "Questie",
        "forever-db": "forever-db",
        "polestar": "Polestar",
        "observed": "observé",
    }
    return labels.get(key, origin or "")


def aggregate_rates(observations: list[dict]) -> dict | None:
    """Build a display object from raw observations.

    Each observation: {rate, unit?, n?, origin, official_forever?, kind?}
    kind: 'official' | 'observed'
    Returns None if no usable rate exists (caller must leave the field empty).
    """
    usable = []
    for obs in observations or []:
        pct = normalize_percent(obs.get("rate"), unit=obs.get("unit"))
        if pct is None:
            continue
        usable.append({**obs, "pct": pct})
    if not usable:
        return None

    official = [o for o in usable if o.get("official_forever") or (o.get("origin") or "").lower() in {FOREVER_OFFICIAL, "forever"} and o.get("kind") == "official"]
    # precedence: explicit official Forever flag
    official = [o for o in usable if o.get("official_forever")]
    if official:
        # If several official Forever figures exist, average those only.
        chosen = official
        approx = len(chosen) > 1
        kind = "official"
        precedence = "forever-official"
    else:
        chosen = usable
        approx = True  # even a single non-official source is approximate (t478u)
        kind = "observed" if all(o.get("kind") == "observed" for o in chosen) else "average"
        precedence = "other"

    weights = []
    for o in chosen:
        n = o.get("n") or o.get("sample") or o.get("sample_size")
        try:
            n = int(n) if n is not None else None
        except (TypeError, ValueError):
            n = None
        if n is not None and n <= 0:
            n = None
        weights.append(n)
    if all(w is not None for w in weights):
        total_w = sum(weights)
        value = sum(o["pct"] * w for o, w in zip(chosen, weights)) / total_w
        weighted = True
    else:
        value = sum(o["pct"] for o in chosen) / len(chosen)
        weighted = False

    labels = []
    for o in chosen:
        lab = _origin_label(o.get("origin"))
        if lab and lab not in labels:
            labels.append(lab)
    if official:
        approx = len(chosen) > 1
    tooltip = ""
    if len(chosen) == 1:
        tooltip = labels[0] if labels else ""
        if chosen[0].get("kind") == "observed" or chosen[0].get("n"):
            n = chosen[0].get("n") or chosen[0].get("sample") or chosen[0].get("sample_size")
            bits = [tooltip, "observé"]
            if n:
                bits.append(f"n={n}")
            tooltip = " · ".join(b for b in bits if b)
    else:
        src = ", ".join(labels) if labels else "sources"
        tooltip = f"moyenne de {len(chosen)} sources : {src}"
        if weighted:
            tooltip += " (pondérée par la taille d’échantillon)"

    return {
        "value": round_sensible(value),
        "value_raw": value,
        "display": format_rate(value, approx=approx),
        "approx": approx,
        "kind": kind if len(chosen) == 1 or official else "average",
        "originLabel": labels[0] if len(labels) == 1 else ("moyenne" if labels else ""),
        "tooltip": tooltip,
        "sourceCount": len(chosen),
        "weighted": weighted,
        "precedence": precedence,
        "observations": [
            {
                "rate": o["pct"],
                "n": o.get("n") or o.get("sample") or o.get("sample_size"),
                "origin": o.get("origin"),
                "kind": o.get("kind") or "observed",
                "version": o.get("version"),
            }
            for o in chosen
        ],
    }
