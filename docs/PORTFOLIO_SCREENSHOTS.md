# Portfolio Screenshot Evidence

Validated: 2026-12-21; dashboard evidence added 2026-12-22.

## Captured files

| File | Evidence | Verification |
|---|---|---|
| `docs/screenshots/dbt_docs_home.png` | dbt documentation website served locally | `dbt docs serve` returned HTTP 200 from `http://127.0.0.1:8080`; generated from the current `target/index.html` |
| `docs/screenshots/dbt_docs_lineage.png` | dbt model page / lineage view | Captured from the local dbt documentation server after the model page loaded |
| `docs/screenshots/graphify_knowledge_graph.png` | Project knowledge graph | Captured from the self-contained `graphify-out/graph.html`; current graph contains 569 nodes and 1,075 links |
| `docs/screenshots/pipeline_validation.png` | Pipeline and dbt validation summary | Generated from the verified `logs/pipeline_steps.txt`, Gold row counts and `dbt build` result; this is a validation evidence card, not a pgAdmin screenshot |
| `docs/screenshots/dashboard_overview.png` | Phase F dashboard overview / KPI cards | Live Flask + PostgreSQL render at 1440px; KPIs reconcile with `reporting/dashboard_queries.sql` (88,101 / 218,966 / 5,139 / 79 / 3,634,233) |
| `docs/screenshots/dashboard_crash_trends.png` | Annual road crash trends and YoY chart | Live render of `analytics.mart_annual_crash_trends`, 7 rows 2018–2024 |
| `docs/screenshots/dashboard_aadt_comparison.png` | AADT headline totals, filters and charts | Live render of `analytics.mart_aadt_traffic_comparison`; grand-total cards, 68 detail rows and top-6 comparison charts |
| `docs/screenshots/dashboard_road_network.png` | Road network composition and coverage | Live render of `analytics.mart_road_network_summary` (218,966 segments) + read-only surface aggregate over `gold.dim_road_segment` |
| `docs/screenshots/dashboard_transport_stops.png` | Transport stop classification and completeness | Live render of `analytics.mart_transport_stop_summary` (5,139 stops) |
| `docs/screenshots/dashboard_mobile.png` | Responsive 420px overview layout | Captured from the same live dashboard at mobile width |

## Not represented as a screenshot

The pgAdmin desktop UI was not automated in this environment. The same
Gold and mart checks were executed directly against the live PostgreSQL
container with `psql`; the query results are recorded in
`docs/END_TO_END_VALIDATION.md`.

Dashboard setup, API contract, reconciliation assertions and limitations are
documented in `docs/DASHBOARD_DOCUMENTATION.md`.
