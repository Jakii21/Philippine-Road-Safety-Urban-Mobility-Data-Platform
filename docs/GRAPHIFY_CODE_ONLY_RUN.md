# Graphify Code-Only Run (2026-12-11)

## Objective

Rebuild the project knowledge graph for the current directory without requiring an LLM API key, per the user's `--code-only` choice.

## Phase 1 — Preflight

- Confirmed `graphify-out/` from an earlier run existed (`graph.json`, `GRAPH_REPORT.md`, `graph.html`).
- First attempt of `graphify .` failed: 17 doc/paper/image files require semantic extraction and no LLM API key was configured.

## Phase 2 — Code-Only Extraction

- Ran `graphify . --code-only`:
  - 9 changed code files re-extracted (AST, local — no LLM)
  - 50 files served unchanged from cache
  - 17 non-code files intentionally skipped (no semantic extraction)
  - 3 large OSM paths ignored via ignore rules
- Wrote `graphify-out/graph.json`: 176 nodes, 428 edges, 9 communities.

## Phase 3 — Clustering and Outputs

- Ran `graphify cluster-only .`:
  - 9 communities reclustered and named
  - `GRAPH_REPORT.md`, `graph.json`, and `graph.html` all updated
  - Curated graph backed up to `graphify-out/` dated subfolder

## Honesty Notes

- Token cost: 0 input / 0 output (code-only, local AST extraction).
- 99% of edges EXTRACTED, 1% INFERRED (4 edges, avg confidence 0.85).
- 17 files were excluded from the graph because semantic extraction was skipped. Document content (e.g. `PH.md`, `Final Architecture.md`) is not represented in the current graph. Re-run `graphify .` with an LLM key to include them.

## Outputs

- `graphify-out/graph.json`
- `graphify-out/graph.html`
- `graphify-out/GRAPH_REPORT.md`
