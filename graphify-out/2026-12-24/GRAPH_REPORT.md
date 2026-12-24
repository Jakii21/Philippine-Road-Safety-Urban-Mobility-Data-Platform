# Graph Report - Philippine Road Safety & Urban Mobility Data Platform  (2026-12-24)

## Corpus Check
- 124 files · ~91,278 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 46 file(s) not represented in the graph (top: .csv 35, (none) 7, .parquet 4)
- WARNING: 46 of 214 files seen (21%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1404 nodes · 3058 edges · 88 communities (51 shown, 37 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 141 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `949bb1aa`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Js
- pandas
- pathlib
- AADT Dashboard Analytics
- chart.umd.min.js
- Platform Architecture
- An
- Js
- CI/CD Configuration
- extract_aadt_tables.py
- Ns
- extract_metro_manila.py
- MMDA Table Inspection
- i
- d
- tn
- postgres
- AADT Traffic Metrics
- Dashboard Rendering
- run_silver.py
- ws
- bn
- n
- json
- Traffic Growth Metrics
- s
- .isHorizontal
- no
- dbt Project Configuration
- Gold Schema
- chart.umd.min.js
- cn
- Zt
- save_table_3_bronze.py
- .parse
- Bt
- Ns
- tn
- json
- osm_common.py
- Vehicle Fleet Composition
- Gold Layer Schema
- bt
- bn
- no
- importlib_util
- jn
- draw
- i
- validate_osm.py
- validate_silver.py
- Cs
- a
- resolveDataElementOptions
- load_mmda_aadt_observations.py
- .drawLabels
- .buildOrUpdateControllers
- AADT Table 3 Extraction
- En
- .parse
- u
- ._generate
- ji
- .getDataset
- ho
- ko
- Vehicle Fleet Comparison
- xo
- .buildOrUpdateControllers
- Fi
- Graphify Code-Only Mode

## God Nodes (most connected - your core abstractions)
1. `Js` - 72 edges
2. `An` - 63 edges
3. `Ns` - 58 edges
4. `s()` - 43 edges
5. `no` - 36 edges
6. `va` - 31 edges
7. `n()` - 30 edges
8. `o()` - 27 edges
9. `d()` - 25 edges
10. `l()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Zero-Cost Infrastructure Constraint (Free/Open-Source Tools)` --semantically_similar_to--> `Simplicity Principle (Simplest Thing That Works)`  [INFERRED] [semantically similar]
  PH.md → .clinerules/Documentation.md
- `main()` --indirect_call--> `connection()`  [INFERRED]
  warehouse/loading/load_osm_dimensions.py → reporting/dashboard/db.py
- `dbt Starter Project README` --conceptually_related_to--> `dbt Core SQL Transformations`  [INFERRED]
  road_safety_analytics/README.md → PH.md
- `graphify Skill` --conceptually_related_to--> `graphify Knowledge Graph Workflow`  [INFERRED]
  .claude/CLAUDE.md → CLAUDE.md
- `graphify Knowledge Graph Workflow` --conceptually_related_to--> `Documentation Per Phase Rule`  [INFERRED]
  CLAUDE.md → .clinerules/Documentation.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **AADT classification by road type and vehicle type** — mmda_aadt_report_aadt, mmda_aadt_report_circumferential_roads, mmda_aadt_report_radial_roads, mmda_aadt_report_major_thoroughfares, mmda_aadt_report_vehicle_types, mmda_aadt_report_table_2 [EXTRACTED 1.00]
- **dbt Analytical Marts Layer** — docs_end_to_end_validation_mart_annual_crash_trends, docs_end_to_end_validation_mart_aadt_traffic_comparison, docs_end_to_end_validation_mart_road_network_summary, docs_end_to_end_validation_mart_transport_stop_summary, docs_end_to_end_validation_dbt_build [EXTRACTED 1.00]
- **Four Gold Layer Tables** — docs_database_schema_and_tables_status_fact_crash_statistics, docs_database_schema_and_tables_status_fact_aadt_observations, docs_database_schema_and_tables_status_dim_road_segment, docs_database_schema_and_tables_status_dim_transport_stop [EXTRACTED 1.00]
- **Vehicle-type AADT comparisons across Metro Manila corridors (2013 vs 2023)** — page_2_preview_table_3, page_2_preview_table_5, page_2_preview_table_6, page_2_preview_table_7, page_2_preview_aadt_metric [EXTRACTED 1.00]
- **Drivers of motorcycle traffic growth** — page_2_preview_motorcycle_growth, page_2_preview_motorcycle_taxi_services, page_2_preview_ecommerce_deliveries, page_2_preview_table_3 [EXTRACTED 1.00]
- **OSM Bronze Extraction Flow** — docs_osm_ingestion_status_osm_source, docs_osm_ingestion_status_osm_pipeline, docs_osm_ingestion_status_roads_geojson, docs_osm_ingestion_status_transport_stops_geojson, ingestion_osm_validate_osm [EXTRACTED 1.00]
- **Philippine Registered Vehicle Fleet Composition 2013-2023** — table_3_crop_preview_car, table_3_crop_preview_motorcycles, table_3_crop_preview_puj, table_3_crop_preview_pub, table_3_crop_preview_total_fleet [EXTRACTED 1.00]
- **Two- and Three-Wheeler Motorization Surge** — table_3_crop_preview_motorcycles, table_3_crop_preview_tricycles, table_3_crop_preview_motorization_shift, table_3_crop_preview_road_safety_exposure [INFERRED 0.75]
- **Three Core Philippine Data Sources and Their Ingestion Modules** — ph_psa_openstat_source, ph_mmda_aadt_source, ph_osm_geofabrik_source, ingestion_module_documentation_psa_ingestion_module, ingestion_module_documentation_mmda_aadt_extractors, ingestion_module_documentation_osm_ingestion [INFERRED 0.80]
- **Decline of Public Utility and Four-Wheeler Fleets** — table_3_crop_preview_car, table_3_crop_preview_puj, table_3_crop_preview_pub, table_3_crop_preview_growth_metric [INFERRED 0.85]
- **Public transport transition: PUV modernization and ride-hailing proliferation** — page_2_preview_puv_modernization_program, page_2_preview_ride_hailing_services, page_2_preview_motorcycle_taxi_services, page_2_preview_table_4 [INFERRED 0.85]
- **Table 3 AADT Extraction with Word Coordinates** — ingestion_mmda_table_3_extract_output_table_3_aadt_by_vehicle_type_overall, ingestion_mmda_table_3_words_output_table_3_word_coordinates, ingestion_mmda_table_3_extract_output_aadt, ingestion_mmda_table_3_extract_output_mmda [INFERRED 0.85]
- **Table Grid Detection and Data Extraction Flow** — table_3_grid_detection_grid_detection_overlay, table_3_grid_detection_table_3, table_3_grid_detection_vehicle_type, table_3_grid_detection_2013_2023_comparison, table_3_grid_detection_growth_decline [INFERRED 0.85]

## Communities (88 total, 37 thin omitted)

### Community 1 - "pandas"
Cohesion: 0.14
Nodes (19): export_silver_datasets(), inspect_silver_values(), append(), build_mmda_silver(), build_table_1(), build_table_2(), build_table_4(), build_vehicle_tables() (+11 more)

### Community 2 - "pathlib"
Cohesion: 0.06
Nodes (15): _a(), Ci(), Eo, f(), generateLabels(), Hs, initialize(), ki() (+7 more)

### Community 3 - "AADT Dashboard Analytics"
Cohesion: 0.06
Nodes (19): aadt_comparison(), _as_share_rows(), crash_trends(), _error(), _group_sums(), overview(), road_network(), _settings() (+11 more)

### Community 4 - "chart.umd.min.js"
Cohesion: 0.04
Nodes (22): aa(), afterDatasetsUpdate(), at(), beforeLayout(), destroy(), dt(), getCenterPoint(), getPixelForTick() (+14 more)

### Community 5 - "Platform Architecture"
Cohesion: 0.07
Nodes (31): build_payload(), Ingestion Runner and Manifest (run_ingestion.py), MMDA AADT Tables 1-7 Extractors and Validators, OpenStreetMap Bronze Ingestion, PSA Error 525 (Cloudflare Connection Issue), PSA Ingestion Module (Extract_psa.py), request_psa_data(), run_ingestion() (+23 more)

### Community 7 - "Js"
Cohesion: 0.07
Nodes (12): ce(), de, he(), kt(), mt(), Qs, qt(), _t() (+4 more)

### Community 8 - "CI/CD Configuration"
Cohesion: 0.07
Nodes (27): runs-on, services, steps, DBT_PROFILES_DIR, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, jobs (+19 more)

### Community 9 - "extract_aadt_tables.py"
Cohesion: 0.12
Nodes (11): _collect_candidates(), extract_rows(), _load_records(), _normalize(), _row_candidates(), _pct_match(), save_table_bronze(), _solve() (+3 more)

### Community 11 - "extract_metro_manila.py"
Cohesion: 0.07
Nodes (34): _build_metadata(), download_pbf(), main(), existing_outputs_valid(), extract(), GeoJSONWriter, main(), MetroManilaExtractor (+26 more)

### Community 12 - "MMDA Table Inspection"
Cohesion: 0.14
Nodes (10): group_words_by_row(), inspect_table_3_words(), inspect_page_2(), inspect_table_1(), inspect_table_2(), inspect_table_3(), validate_table_1(), to_number() (+2 more)

### Community 13 - "i"
Cohesion: 0.12
Nodes (17): beforeDatasetDraw(), beforeDatasetsDraw(), beforeDraw(), ca(), da(), ea(), fa(), fs() (+9 more)

### Community 16 - "postgres"
Cohesion: 0.11
Nodes (18): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, container_name (+10 more)

### Community 17 - "AADT Traffic Metrics"
Cohesion: 0.19
Nodes (19): Annual Average Daily Traffic (AADT), AADT Growth, 2013-2023 (43.4%), Aurora Boulevard, Cars, Circumferential Roads, Commonwealth Avenue, Department of Public Works and Highways (DPWH), EDSA (+11 more)

### Community 18 - "Dashboard Rendering"
Cohesion: 0.33
Nodes (18): colorForPct(), el(), getJson(), kpiCard(), loadAll(), makeTable(), renderAadt(), renderAadtFiltered() (+10 more)

### Community 19 - "run_silver.py"
Cohesion: 0.18
Nodes (10): build_osm_silver(), latest_osm_run(), read_stream_rows(), wkt(), bronze_provenance(), now_iso(), sha256_file(), frame_summary() (+2 more)

### Community 20 - "ws"
Cohesion: 0.14
Nodes (12): be(), ct(), ge(), gs(), ms(), pe(), ps(), _s() (+4 more)

### Community 21 - "bn"
Cohesion: 0.15
Nodes (4): bn, dn(), pn(), un()

### Community 22 - "n"
Cohesion: 0.17
Nodes (18): b(), Do(), e(), ei(), g(), gi(), je(), m() (+10 more)

### Community 23 - "json"
Cohesion: 0.14
Nodes (15): PSA Seven-Year Crash Series (2018-2024), PSA Seven-Year Extraction Configuration, save_table_1_bronze(), save_table_2_bronze(), build_payload(), request_psa_data(), run_ingestion(), save_raw_data() (+7 more)

### Community 24 - "Traffic Growth Metrics"
Cohesion: 0.25
Nodes (18): Annual Average Daily Traffic (AADT), Commonwealth Avenue, E-commerce delivery growth, EDSA, MMDA traffic monitoring data, Motorcycle AADT growth (286.5%, 2013–2023), Motorcycle ride-hailing / taxi services (Angkas, Joyride, Move It), Page 2: MMDA AADT by Vehicle Type and Purpose (2013–2023) (+10 more)

### Community 25 - "s"
Cohesion: 0.09
Nodes (24): _calculateBarIndexPixels(), De(), Fn(), _getRuler(), _getStackCount(), _getStackIndex(), _getStacks(), Gn() (+16 more)

### Community 27 - "no"
Cohesion: 0.09
Nodes (11): Bo(), buildLookupTable(), eo(), et(), Fo(), _generate(), _getTimestampsForTable(), initOffsets() (+3 more)

### Community 28 - "dbt Project Configuration"
Cohesion: 0.12
Nodes (16): analysis-paths, clean-targets, macro-paths, +materialized, model-paths, models, road_safety_analytics, name (+8 more)

### Community 29 - "Gold Schema"
Cohesion: 0.05
Nodes (41): analytics Schema (Planned dbt Layer), gold.dim_road_segment, gold.dim_transport_stop, gold.fact_aadt_observations, gold.fact_crash_statistics, Gold Schema, dbt build, ingestion_manifest_*.json (+33 more)

### Community 30 - "chart.umd.min.js"
Cohesion: 0.17
Nodes (10): to_number(), validate_table_3(), to_number(), validate_table_4(), to_number(), validate_table_5(), to_number(), validate_table_6() (+2 more)

### Community 31 - "cn"
Cohesion: 0.18
Nodes (10): an(), cn(), hn(), Jn(), kn(), ln(), qn(), rn() (+2 more)

### Community 33 - "save_table_3_bronze.py"
Cohesion: 0.46
Nodes (5): extract_table_3_rows(), parse_num(), save_table_3_bronze(), to_number(), validate_rows()

### Community 35 - "Bt"
Cohesion: 0.28
Nodes (7): Bt(), Ft(), Gt(), It(), jt(), vt(), zt()

### Community 39 - "osm_common.py"
Cohesion: 0.17
Nodes (6): a(), buildTicks(), determineDataLimits(), Di(), init(), po()

### Community 40 - "Vehicle Fleet Composition"
Cohesion: 0.32
Nodes (13): Car (1,739,180 to 1,700,890), Growth / (Decline) in Volume and Percent, Motorcycles (433,340 to 1,674,646), Shift from Public/Private Four-Wheeler Fleet to Two- and Three-Wheelers, PUB - Public Utility Bus (36,551 to 21,107), PUJ - Public Utility Jeepney (193,221 to 95,659), Fleet Composition as Road-Safety Exposure Baseline, Table 3: Registered Motor Vehicles by Type, 2013 vs 2023 (+5 more)

### Community 41 - "Gold Layer Schema"
Cohesion: 0.26
Nodes (12): gold.dim_road_segment, gold.dim_transport_stop, gold.fact_aadt_observations, gold.fact_crash_statistics, idx_aadt_source_table, idx_aadt_thoroughfare, idx_aadt_vehicle_type, idx_crash_statistics_year (+4 more)

### Community 43 - "bn"
Cohesion: 0.14
Nodes (10): hi(), _i(), j(), Ni(), pi(), r(), ri(), v() (+2 more)

### Community 46 - "jn"
Cohesion: 0.33
Nodes (5): es(), is(), Qi(), ss(), ts()

### Community 48 - "i"
Cohesion: 0.24
Nodes (4): getLabelAndValue(), getMaxOverflow(), $n, resolveDataElementOptions()

### Community 49 - "validate_osm.py"
Cohesion: 0.29
Nodes (3): nn(), on(), sn

### Community 50 - "validate_silver.py"
Cohesion: 0.50
Nodes (6): read(), validate_manifest(), validate_mmda(), validate_osm(), validate_psa(), validate_silver()

### Community 51 - "Cs"
Cohesion: 0.51
Nodes (9): bar(), destroy(), doughnut(), getCanvas(), groupedHorizontalBar(), line(), merge(), render() (+1 more)

### Community 52 - "a"
Cohesion: 0.25
Nodes (9): ao(), draw(), Ee(), Le(), lo(), Re(), ro(), size() (+1 more)

### Community 53 - "resolveDataElementOptions"
Cohesion: 0.20
Nodes (9): data_tests, description, name, accepted_values, models, columns, description, name (+1 more)

### Community 54 - "load_mmda_aadt_observations.py"
Cohesion: 0.09
Nodes (28): DDL Reproducibility Proof (Scratch Database), test_api_request(), apply_ddl(), create_database_engine(), main(), verify_schema(), clean_value(), create_database_engine() (+20 more)

### Community 57 - "AADT Table 3 Extraction"
Cohesion: 0.33
Nodes (9): Average Annual Daily Traffic (AADT), MMDA (Source), Motorcycles (Vehicle Type), Table 3: AADT by Vehicle Type (Overall), Table 6 (Referenced Comparison Table), Tricycles (Vehicle Type), Motorcycles (Word Coordinate Entry), Table 3 Word Coordinates (+1 more)

### Community 58 - "En"
Cohesion: 0.31
Nodes (9): ai(), dataset(), _e(), index(), ji(), nearest(), q(), ve() (+1 more)

### Community 61 - "u"
Cohesion: 0.22
Nodes (8): sources, description, name, schema, tables, description, name, version

### Community 62 - "._generate"
Cohesion: 0.22
Nodes (8): data_tests, name, accepted_values, models, columns, description, name, version

### Community 64 - "ji"
Cohesion: 0.24
Nodes (6): addElements(), Bn(), _calculateBarValuePixels(), pt(), update(), updateElements()

### Community 67 - ".getDataset"
Cohesion: 0.50
Nodes (3): fe(), ks(), Sn()

### Community 68 - "ho"
Cohesion: 0.21
Nodes (12): ho(), inRange(), inXRange(), inYRange(), K(), la(), li(), oo() (+4 more)

### Community 69 - "ko"
Cohesion: 0.12
Nodes (5): Ae(), configure(), getValueForPixel(), ko, xo

### Community 71 - "Vehicle Fleet Comparison"
Cohesion: 0.40
Nodes (6): 2013 vs 2023 Vehicle Count Comparison, Grid/Table Structure Detection Overlay (circles at intersections, cell bounding boxes), Growth/Decline (Volume and %), Insight: Motorcycles Grew 286.5% (+1,241,306) While PUJs and PUBs Declined, Table 3: Registered Vehicles by Type (2013 vs 2023), Vehicle Type Rows (Car, PUJ, PUB, Truck, Trailer, Motorcycles, Tricycles, Total)

### Community 72 - "xo"
Cohesion: 0.40
Nodes (3): Bi(), Fi(), zi()

### Community 77 - "Graphify Code-Only Mode"
Cohesion: 0.67
Nodes (3): Graphify --code-only Mode, Graphify Code-Only Honesty Notes, graphify-out Output Files

## Knowledge Gaps
- **40 isolated node(s):** `OpenStreetMap / Geofabrik Philippines PBF Source`, `Metro Manila Study Area Bounding Box`, `Silver Normalization Rules`, `pandas and pyarrow Dependencies`, `Aurora Boulevard` (+35 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 335 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Js` connect `Js` to `chart.umd.min.js`, `ko`, `osm_common.py`, `no`, `d`, `n`, `.drawLabels`, `.isHorizontal`, `.parse`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `s()` (e.g. with `ho()` and `ii()`) actually correct?**
  _`s()` has 13 INFERRED edges - model-reasoned connections that need verification._
- **What connects `OpenStreetMap / Geofabrik Philippines PBF Source`, `Metro Manila Study Area Bounding Box`, `Silver Normalization Rules` to the rest of the system?**
  _40 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pandas` be split into smaller, more focused modules?**
  _Cohesion score 0.13813813813813813 - nodes in this community are weakly interconnected._
- **Why does `Ns` connect `Ns` to `Zt`, `ji`, `.parse`, `chart.umd.min.js`, `osm_common.py`, `.buildOrUpdateControllers`, `importlib_util`, `i`, `n`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.055087719298245616 - nodes in this community are weakly interconnected._
- **Why does `An` connect `An` to `.getDataset`, `chart.umd.min.js`, `Ns`, `tn`, `bt`, `tn`, `.buildOrUpdateControllers`, `s`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._