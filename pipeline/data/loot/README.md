# Loot pipeline (t476u–t478u)

Authorized, incremental import of item↔source relations for Wowkipedia.

- Public file: `wiki/loot-index.json` (display rates only, discreet origin label).
- Internal provenance: `pipeline/data/internal/loot/relations.jsonl`.
- Staging input: `pipeline/data/staging/loot/*.json` (one file per source/version).
- Community stats schema: `community-stats.schema.json` — **not activated**.

Rules: never invent rates; unknown rate stays empty (never shown as 0 %). Official Forever probabilities take precedence and are shown without « ≈ ». Other rates (Classic, AtlasLoot, Questie, forever-db, etc.) may be imported when the item is present in the Forever client and the licence allows reuse; they are shown as approximate (« ≈ ») and, if several differ, as a weighted/simple average. Wowhead is not scraped.

Run: `python3 pipeline/scripts/import-loot.py`
