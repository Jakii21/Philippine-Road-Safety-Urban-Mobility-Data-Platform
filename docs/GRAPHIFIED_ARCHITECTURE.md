# Graphified Architecture

## Objective

Provide a readable architecture and data-lineage graph for the Philippine Road Safety & Urban Mobility Data Platform without introducing new runtime dependencies or making additional requests to the PSA server.

## Graph output

The canonical Mermaid graph is maintained in [`Final Architecture.md`](../Final%20Architecture.md). It covers:

1. Official and open data sources.
2. Python ingestion processes.
3. Bronze source snapshots.
4. Quality and provenance gates.
5. Silver, warehouse, transformation, and Gold layers.
6. Planned Airflow orchestration and Power BI delivery.

## Repository-grounded status

| Area | Current evidence | Graph status |
|---|---|---|
| PSA source and ingestion | Metadata, test response, and the completed 2018–2024 seven-year extraction (HTTP 525 resolved 2026-12-11) are all preserved in Bronze with provenance metadata. | Complete |
| MMDA source and ingestion | Tables 1–7 Bronze CSV/metadata outputs exist, with validation scripts for structure, growth-math and subtotal checks, plus a runner/manifest (`ingestion/run_ingestion.py`) that enumerates all sources and their outputs. | Complete |
| OSM / Geofabrik | The Philippines PBF is downloaded with size/SHA-256 metadata and filtered to the Metro Manila bbox; 218,966 road features and 5,139 transport stops are extracted as GeoJSON and validated (geometry, feature counts, checksums, known roads). | Complete |
| Silver Parquet layer | `processing/silver/` builds `data/silver/psa/psa_road_crashes.parquet` (7 rows), `data/silver/mmda/mmda_aadt_observations.parquet` (79 rows, Tables 1–7), `data/silver/openstreetmap/roads.parquet` (218,966 rows) and `data/silver/openstreetmap/transport_stops.parquet` (5,139 rows), plus `data/silver/silver_manifest.json`; all validated by `processing/silver/validate_silver.py`. | Complete |
| PostgreSQL + PostGIS | Docker Compose PostGIS 16-3.5 service; executable DDL (`warehouse/ddl/001_create_gold_schema.sql` + `apply_gold_ddl.py`) creates the `gold` schema and four tables; three loaders in `warehouse/loading/` load them transactionally with self-verification. Documented in `docs/WAREHOUSE_LOADING_STATUS.md`. | Complete |
| Gold marts | `gold.fact_crash_statistics`, `gold.fact_aadt_observations`, `gold.dim_road_segment`, `gold.dim_transport_stop` are loaded directly from Silver by the Python loaders (no dbt). | Complete |
| dbt transformations | Required by the project design, but no dbt project was found. | Planned |
| Airflow orchestration | Required by the project design, but no DAG was found. | Planned |
| Power BI delivery | Listed as the target BI consumer, but no dashboard artifact was found. | Planned |

## Interpretation rules

The graph describes data movement and platform responsibilities. It does not claim that the PSA, MMDA, and OSM datasets are directly joinable or statistically comparable. Any future integration must document the common geography, time period, classification, and aggregation level used.

## Renderability

The graph uses standard Mermaid `flowchart LR` syntax and renders in Mermaid-capable Markdown viewers, including GitHub and compatible VS Code extensions. Graphviz was not required or installed, so no external graph-rendering dependency was added.

## Validation

- Confirmed the project already uses Mermaid in `Final Architecture.md`.
- Confirmed the source data and metadata files referenced by the graph exist in the repository.
- Confirmed no PSA endpoint was called during graph generation.
- 2026-12-11 update: the PSA seven-year extraction was completed after HTTP 525
  was resolved; `Q3` (PSA completeness) and `V1` (Silver Parquet datasets)
  were moved from pending/planned to complete in the graph. No PSA API
  request was made for the Silver build — it uses the saved Bronze CSV only.
- 2026-12-19 update: added the Python Gold loaders (`L1`), the PostGIS `gold`
  schema (`W1`) and the four Gold tables (`G1`–`G3`) as complete in the graph,
  together with the reproducible DDL under `warehouse/ddl/`. dbt (`T1`, `T2`),
  Airflow and Power BI remain planned. Verified live on 2026-12-19: the DDL
  rebuilds an identical schema in a fresh database, all three loaders run
  against it, and the live `road_safety_dw` Gold tables hold their expected
  row counts (7 / 79 / 218,966 / 5,139) with clean NULL handling (see
  `docs/WAREHOUSE_LOADING_STATUS.md`).
