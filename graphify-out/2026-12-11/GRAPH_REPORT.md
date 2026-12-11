# Graph Report - Philippine Road Safety & Urban Mobility Data Platform  (2026-12-11)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 174 nodes · 419 edges · 9 communities
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d5089d60`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- extract_aadt_tables.py
- pathlib
- osm_common.py
- extract_metro_manila.py
- validate_osm.py
- json
- importlib_util
- run_ingestion.py
- save_table_3_bronze.py

## God Nodes (most connected - your core abstractions)
1. `extract()` - 22 edges
2. `download_pbf()` - 15 edges
3. `validate()` - 12 edges
4. `sha256_file()` - 11 edges
5. `relative_to_project()` - 10 edges
6. `save_table_bronze()` - 9 edges
7. `GeoJSONWriter` - 8 edges
8. `extract_rows()` - 7 edges
9. `write_json()` - 7 edges
10. `find_latest_pbf()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `validate_download()` --calls--> `find_latest_pbf()`  [EXTRACTED]
  ingestion/osm/validate_osm.py → ingestion/osm/osm_common.py
- `extract()` --calls--> `iso_now()`  [EXTRACTED]
  ingestion/osm/extract_metro_manila.py → ingestion/osm/osm_common.py
- `extract()` --calls--> `relative_to_project()`  [EXTRACTED]
  ingestion/osm/extract_metro_manila.py → ingestion/osm/osm_common.py
- `validate()` --calls--> `relative_to_project()`  [EXTRACTED]
  ingestion/osm/validate_osm.py → ingestion/osm/osm_common.py
- `validate_download()` --calls--> `relative_to_project()`  [EXTRACTED]
  ingestion/osm/validate_osm.py → ingestion/osm/osm_common.py

## Import Cycles
- None detected.

## Communities (9 total, 0 thin omitted)

### Community 0 - "extract_aadt_tables.py"
Cohesion: 0.12
Nodes (11): _collect_candidates(), extract_rows(), _load_records(), _normalize(), _row_candidates(), _pct_match(), save_table_bronze(), _solve() (+3 more)

### Community 1 - "pathlib"
Cohesion: 0.14
Nodes (11): group_words_by_row(), inspect_table_3_words(), inspect_page_2(), inspect_table_1(), inspect_table_2(), inspect_table_3(), save_table_1_bronze(), save_table_2_bronze() (+3 more)

### Community 2 - "osm_common.py"
Cohesion: 0.19
Nodes (12): _build_metadata(), download_pbf(), main(), iso_now(), local_now(), relative_to_project(), retrieval_date_for(), retrieval_dir() (+4 more)

### Community 3 - "extract_metro_manila.py"
Cohesion: 0.14
Nodes (9): extract(), GeoJSONWriter, main(), MetroManilaExtractor, _osmium_version(), _write_summary(), find_latest_pbf(), in_bbox() (+1 more)

### Community 4 - "validate_osm.py"
Cohesion: 0.24
Nodes (10): bbox_polygon(), latest_extract_dir(), latest_metadata(), main(), validate(), validate_download(), validate_known_roads(), validate_roads() (+2 more)

### Community 5 - "json"
Cohesion: 0.25
Nodes (8): build_payload(), request_psa_data(), run_ingestion(), save_raw_data(), inspect_metadata(), inspect_response(), test_api_request(), test_csv_request()

### Community 6 - "importlib_util"
Cohesion: 0.17
Nodes (10): to_number(), validate_table_3(), to_number(), validate_table_4(), to_number(), validate_table_5(), to_number(), validate_table_6() (+2 more)

### Community 7 - "run_ingestion.py"
Cohesion: 0.29
Nodes (6): build_manifest(), collect_outputs(), _describe_output(), main(), print_summary(), run_script()

### Community 8 - "save_table_3_bronze.py"
Cohesion: 0.46
Nodes (5): extract_table_3_rows(), parse_num(), save_table_3_bronze(), to_number(), validate_rows()

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `extract()` connect `extract_metro_manila.py` to `osm_common.py`, `json`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `extract()` (e.g. with `.abort()` and `.close()`) actually correct?**
  _`extract()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `extract_aadt_tables.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Why does `save_table_bronze()` connect `extract_aadt_tables.py` to `pathlib`, `json`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.14245014245014245 - nodes in this community are weakly interconnected._
- **Should `extract_metro_manila.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13666666666666666 - nodes in this community are weakly interconnected._