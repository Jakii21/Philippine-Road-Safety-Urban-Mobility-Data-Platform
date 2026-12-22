# Graphify Code-Only Run (2026-12-20)

Rebuild of the project knowledge graph after the core dbt completion
(marts, tests, pipeline runner, CI, docs) — same no-API-key,
`--code-only` approach as the 2026-12-11 run.

## Preflight

- No LLM API key configured (ANTHROPIC / OPENAI absent), so the plain
  `graphify .` precheck fails on 27 doc/paper/image files needing
  semantic extraction.
- `--code-only` used: local AST extraction, no LLM, 0 token cost.
- `graphifyy[sql]` (tree-sitter SQL) was missing; installed into the
  project venv so the 16 `.sql` files (dbt models/tests, Gold DDL,
  dashboard SQL) participate in extraction.

## Extraction

- `graphify . --code-only`: 47 changed code files re-extracted
  (25 from AST cache), 57 unchanged, 0 deleted.
- 5 paths ignored by ignore rules (`.env`, OSM geojson snapshots).
- 39 of 170 files (23%) have no supported extractor and are absent
  from the graph (CSV/parquet/JSON/YAML data files, `__init__`-less
  helpers, manifests).

## Clustering and outputs

- `graphify cluster-only .`: 31 communities, `GRAPH_REPORT.md`,
  `graph.json` and `graph.html` regenerated.
- Prior curated graph backed up to `graphify-out/2026-12-20/`.
- Built from commit `66aa8544` (the "Complete dbt marts, tests, docs,
  pipeline runner and CI" commit).

## Graph summary

- 401 nodes, 805 edges, 31 communities (15 shown, 16 thin omitted).
- 99% EXTRACTED edges, 1% INFERRED (6 edges, avg confidence 0.85),
  0% ambiguous.
- No import cycles detected.
- God nodes: `extract()`, `download_pbf()`, `sha256_file()`,
  `validate()`, `build_vehicle_tables()` — i.e. the ingestion and
  Silver builders remain the hub of the codebase.

## Post-commit graph refresh (2026-12-21)

- After the 2026-12-20 commit (`2a8c4988`), graphify re-clustered the
  curated graph and merged 72 inferred semantic links from the
  documentation corpus: 569 nodes, 1,075 edges, 29 communities; 93%
  EXTRACTED and 7% INFERRED (average confidence 0.83), 0% ambiguous,
  0 token cost.
- The previous 401-node, code-only graph was preserved under
  `graphify-out/2026-12-21/` (its `GRAPH_REPORT.md` header still says
  2026-12-20 because the backup was copied from the pre-refresh build).
- `graphify update .` confirmed on 2026-12-21 that no code files had
  changed since the refresh, so the graph stayed current after the
  portfolio-screenshot additions.

## Honesty notes

- 15 of 16 `.sql` files yielded no symbols: tree-sitter SQL models
  table/function definitions, and dbt models/tests are SELECT scripts
  (jinja templates) without such definitions. Only
  `warehouse/ddl/001_create_gold_schema.sql` (CREATE TABLE)
  contributed nodes. The dbt layer is therefore visible in the graph
  mostly via its Python-side consumers and the Gold DDL, not via the
  model SELECT logic.
- The 27 non-code files (docs, PDF, images, PH.md, Final
  Architecture.md, …) are not in the graph; a full run with an LLM
  key would add them.
- `ingestion/mmda/analyze_table_1.py` models no symbols (analysis
  script).
