# Graphified Architecture

## Objective

Provide a readable architecture and data-lineage graph for the Philippine Road Safety & Urban Mobility Data Platform without introducing new runtime dependencies or making additional requests to the PSA server.

## Graph output

The canonical Mermaid graph is maintained in [`Final Architecture.md`](../Final%20Architecture.md). It covers:

1. Official and open data sources.
2. Python ingestion processes.
3. Bronze source snapshots.
4. Quality and provenance gates.
5. Planned Silver, warehouse, transformation, and Gold layers.
6. Planned Airflow orchestration and Power BI delivery.

## Repository-grounded status

| Area | Current evidence | Graph status |
|---|---|---|
| PSA source and ingestion | Metadata is available; the extractor is configured for 2018–2024; multi-year extraction is pending because the server returned HTTP 525. | Partial |
| MMDA source and ingestion | Tables 1–7 Bronze CSV/metadata outputs exist, with validation scripts for structure, growth-math and subtotal checks, plus a runner/manifest (`ingestion/run_ingestion.py`) that enumerates all sources and their outputs. | Complete |
| OSM / Geofabrik | The Philippines PBF is downloaded with size/SHA-256 metadata and filtered to the Metro Manila bbox; 218,966 road features and 5,139 transport stops are extracted as GeoJSON and validated (geometry, feature counts, checksums, known roads). | Complete |
| Silver Parquet layer | Required by the project design, but no Silver output was found. | Planned |
| PostgreSQL + PostGIS | Required by the project design, but no warehouse configuration or load artifact was found. | Planned |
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
- Confirmed the graph keeps PSA Error 525 as an explicit pending status rather than implying seven-year extraction completion.
