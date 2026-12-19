# Graph Report - Philippine Road Safety & Urban Mobility Data Platform  (2026-12-20)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 401 nodes · 805 edges · 31 communities (15 shown, 16 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `66aa8544`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- extract_aadt_tables.py
- extract_metro_manila.py
- load_mmda_aadt_observations.py
- extract_metro_manila.py
- validate_osm.py
- json
- importlib_util
- postgres
- dbt_project.yml
- validate_osm.py
- importlib_util
- 001_create_gold_schema.sql
- models
- sources
- models

## God Nodes (most connected - your core abstractions)
1. `extract()` - 23 edges
2. `download_pbf()` - 16 edges
3. `sha256_file()` - 12 edges
4. `validate()` - 12 edges
5. `build_vehicle_tables()` - 11 edges
6. `read_metadata()` - 11 edges
7. `build_table_1()` - 10 edges
8. `build_table_2()` - 10 edges
9. `build_table_4()` - 10 edges
10. `read_bronze_rows()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `validate()` --calls--> `relative_to_project()`  [EXTRACTED]
  ingestion/osm/validate_osm.py → ingestion/osm/osm_common.py
- `validate()` --calls--> `sha256_file()`  [EXTRACTED]
  ingestion/osm/validate_osm.py → ingestion/osm/osm_common.py
- `download_pbf()` --calls--> `find_latest_pbf()`  [EXTRACTED]
  ingestion/osm/download_philippines_pbf.py → ingestion/osm/osm_common.py
- `download_pbf()` --calls--> `iso_now()`  [EXTRACTED]
  ingestion/osm/download_philippines_pbf.py → ingestion/osm/osm_common.py
- `download_pbf()` --calls--> `relative_to_project()`  [EXTRACTED]
  ingestion/osm/download_philippines_pbf.py → ingestion/osm/osm_common.py

## Import Cycles
- None detected.

## Communities (31 total, 16 thin omitted)

### Community 0 - "extract_aadt_tables.py"
Cohesion: 0.08
Nodes (30): export_silver_datasets(), inspect_silver_values(), append(), build_mmda_silver(), build_table_1(), build_table_2(), build_table_4(), build_vehicle_tables() (+22 more)

### Community 1 - "extract_metro_manila.py"
Cohesion: 0.10
Nodes (23): _build_metadata(), download_pbf(), main(), existing_outputs_valid(), extract(), GeoJSONWriter, main(), MetroManilaExtractor (+15 more)

### Community 2 - "load_mmda_aadt_observations.py"
Cohesion: 0.10
Nodes (27): test_api_request(), apply_ddl(), create_database_engine(), main(), verify_schema(), clean_value(), create_database_engine(), extract_data() (+19 more)

### Community 3 - "extract_metro_manila.py"
Cohesion: 0.12
Nodes (16): group_words_by_row(), inspect_table_3_words(), inspect_page_2(), inspect_table_1(), inspect_table_2(), inspect_table_3(), save_table_1_bronze(), save_table_2_bronze() (+8 more)

### Community 4 - "validate_osm.py"
Cohesion: 0.12
Nodes (19): build_payload(), request_psa_data(), run_ingestion(), save_raw_data(), inspect_metadata(), inspect_response(), test_csv_request(), build_manifest() (+11 more)

### Community 5 - "json"
Cohesion: 0.07
Nodes (27): runs-on, services, steps, DBT_PROFILES_DIR, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, jobs (+19 more)

### Community 6 - "importlib_util"
Cohesion: 0.12
Nodes (11): _collect_candidates(), extract_rows(), _load_records(), _normalize(), _row_candidates(), _pct_match(), save_table_bronze(), _solve() (+3 more)

### Community 7 - "postgres"
Cohesion: 0.11
Nodes (18): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, container_name (+10 more)

### Community 8 - "dbt_project.yml"
Cohesion: 0.12
Nodes (16): analysis-paths, clean-targets, macro-paths, +materialized, model-paths, models, road_safety_analytics, name (+8 more)

### Community 9 - "validate_osm.py"
Cohesion: 0.25
Nodes (9): bbox_polygon(), latest_extract_dir(), latest_metadata(), main(), validate(), validate_known_roads(), validate_roads(), validate_stops() (+1 more)

### Community 10 - "importlib_util"
Cohesion: 0.17
Nodes (10): to_number(), validate_table_3(), to_number(), validate_table_4(), to_number(), validate_table_5(), to_number(), validate_table_6() (+2 more)

### Community 11 - "001_create_gold_schema.sql"
Cohesion: 0.26
Nodes (12): gold.dim_road_segment, gold.dim_transport_stop, gold.fact_aadt_observations, gold.fact_crash_statistics, idx_aadt_source_table, idx_aadt_thoroughfare, idx_aadt_vehicle_type, idx_crash_statistics_year (+4 more)

### Community 12 - "models"
Cohesion: 0.20
Nodes (9): data_tests, description, name, accepted_values, models, columns, description, name (+1 more)

### Community 13 - "sources"
Cohesion: 0.22
Nodes (8): sources, description, name, schema, tables, description, name, version

### Community 14 - "models"
Cohesion: 0.22
Nodes (8): data_tests, name, accepted_values, models, columns, description, name, version

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `extract()` connect `extract_metro_manila.py` to `load_mmda_aadt_observations.py`, `validate_osm.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `extract()` (e.g. with `.abort()` and `.close()`) actually correct?**
  _`extract()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `extract_aadt_tables.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08135593220338982 - nodes in this community are weakly interconnected._
- **Why does `read_metadata()` connect `extract_aadt_tables.py` to `validate_osm.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `extract_metro_manila.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09724238026124818 - nodes in this community are weakly interconnected._
- **Should `load_mmda_aadt_observations.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09851551956815115 - nodes in this community are weakly interconnected._
- **Should `extract_metro_manila.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11586452762923351 - nodes in this community are weakly interconnected._