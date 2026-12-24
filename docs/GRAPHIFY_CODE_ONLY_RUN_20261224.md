# Graphify Code-Only Run (2026-12-24)

## Objective

Refresh the project knowledge graph (`/graphify .`) after recent code/doc changes, without an LLM API key, per the established `--code-only` choice.

## Phases

1. **Incremental update** — `graphify update .`
   - Re-extracted 5 of 168 scanned changed files (AST, local — no LLM).
2. **Full code-only extraction** — `graphify . --code-only`
   - 10 re-queued code files served from AST cache (100%).
   - 20 non-code files (10 docs, 10 images) intentionally skipped — no LLM extraction.
   - 6 paths ignored via ignore rules (`.env`, OSM geojson snapshots).
   - 46 files have no supported extractor (`.csv`, `.parquet`, `.gitkeep`, ...) and remain outside the graph.
3. **Clustering** — `graphify cluster-only .`
   - 88 communities re-clustered; 16 communities renamed by hub (LLM label refresh skipped in code-only mode).
   - Curated graph backed up to `graphify-out/2026-12-24/`.

## Result

- `graph.json`, `graph.html`, `GRAPH_REPORT.md` rebuilt: **1404 nodes, 3058 edges, 88 communities**.
- Extraction: 95% EXTRACTED, 5% INFERRED (141 INFERRED edges, avg confidence 0.85).
- Built from commit `949bb1aa`.

## Honesty Notes

- Token cost: 0 input / 0 output (code-only, local AST extraction).
- Document content (10 docs, 10 images) is **not** represented — semantic extraction requires an LLM key. Re-run `graphify .` with an API key (GEMINI_API_KEY / GOOGLE_API_KEY configured) to include them.
- 46 data/config files lack a supported extractor and are missing from the graph by design.

## Outputs

- `graphify-out/graph.json`
- `graphify-out/graph.html`
- `graphify-out/GRAPH_REPORT.md`
- `graphify-out/2026-12-24/` (backup of the previous curated graph)
