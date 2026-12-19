# Graph Report - Philippine Road Safety & Urban Mobility Data Platform  (2026-12-19)

## Corpus Check
- 83 files · ~63,878 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 33 file(s) not represented in the graph (top: .csv 28, .parquet 4, (none) 1)
- WARNING: 33 of 137 files seen (24%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 298 nodes · 716 edges · 10 communities
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a459333f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- extract_aadt_tables.py
- extract_metro_manila.py
- pandas
- extract_metro_manila.py
- validate_osm.py
- json
- importlib_util
- load_mmda_aadt_observations.py
- postgres
- validate_silver.py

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
- `table_record()` --calls--> `parse_aadt_value()`  [EXTRACTED]
  processing/silver/build_silver_mmda.py → processing/silver/common.py
- `table_record()` --calls--> `parse_percentage()`  [EXTRACTED]
  processing/silver/build_silver_mmda.py → processing/silver/common.py
- `build_table_1()` --calls--> `latest_bronze()`  [EXTRACTED]
  processing/silver/build_silver_mmda.py → processing/silver/common.py

## Import Cycles
- None detected.

## Communities (10 total, 0 thin omitted)

### Community 0 - "extract_aadt_tables.py"
Cohesion: 0.12
Nodes (11): _collect_candidates(), extract_rows(), _load_records(), _normalize(), _row_candidates(), _pct_match(), save_table_bronze(), _solve() (+3 more)

### Community 1 - "extract_metro_manila.py"
Cohesion: 0.10
Nodes (23): _build_metadata(), download_pbf(), main(), existing_outputs_valid(), extract(), GeoJSONWriter, main(), MetroManilaExtractor (+15 more)

### Community 2 - "pandas"
Cohesion: 0.08
Nodes (30): export_silver_datasets(), inspect_silver_values(), append(), build_mmda_silver(), build_table_1(), build_table_2(), build_table_4(), build_vehicle_tables() (+22 more)

### Community 3 - "extract_metro_manila.py"
Cohesion: 0.11
Nodes (16): group_words_by_row(), inspect_table_3_words(), inspect_page_2(), inspect_table_1(), inspect_table_2(), inspect_table_3(), save_table_1_bronze(), save_table_2_bronze() (+8 more)

### Community 4 - "validate_osm.py"
Cohesion: 0.15
Nodes (13): build_payload(), request_psa_data(), run_ingestion(), save_raw_data(), inspect_metadata(), inspect_response(), test_csv_request(), build_manifest() (+5 more)

### Community 5 - "json"
Cohesion: 0.25
Nodes (9): bbox_polygon(), latest_extract_dir(), latest_metadata(), main(), validate(), validate_known_roads(), validate_roads(), validate_stops() (+1 more)

### Community 6 - "importlib_util"
Cohesion: 0.17
Nodes (10): to_number(), validate_table_3(), to_number(), validate_table_4(), to_number(), validate_table_5(), to_number(), validate_table_6() (+2 more)

### Community 7 - "load_mmda_aadt_observations.py"
Cohesion: 0.10
Nodes (27): test_api_request(), apply_ddl(), create_database_engine(), main(), verify_schema(), clean_value(), create_database_engine(), extract_data() (+19 more)

### Community 8 - "postgres"
Cohesion: 0.11
Nodes (18): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, container_name (+10 more)

### Community 9 - "validate_silver.py"
Cohesion: 0.50
Nodes (6): read(), validate_manifest(), validate_mmda(), validate_osm(), validate_psa(), validate_silver()

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `extract()` connect `extract_metro_manila.py` to `validate_osm.py`, `load_mmda_aadt_observations.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `extract()` (e.g. with `.abort()` and `.close()`) actually correct?**
  _`extract()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `extract_aadt_tables.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Why does `read_metadata()` connect `pandas` to `validate_osm.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `extract_metro_manila.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09869375907111756 - nodes in this community are weakly interconnected._
- **Should `pandas` be split into smaller, more focused modules?**
  _Cohesion score 0.08240794856808883 - nodes in this community are weakly interconnected._
- **Should `extract_metro_manila.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1126984126984127 - nodes in this community are weakly interconnected._