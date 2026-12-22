# Graph Report - Philippine Road Safety & Urban Mobility Data Platform  (2026-12-22)

## Corpus Check
- 116 files · ~85,378 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 39 file(s) not represented in the graph (top: .csv 28, (none) 7, .parquet 4)

## Summary
- 1414 nodes · 3101 edges · 78 communities (59 shown, 19 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 164 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bf82c414`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- extract_metro_manila.py
- Silver MMDA Processing
- pathlib
- Warehouse DDL & PSA Probing
- Schema Status & Validation Docs
- dbt Validation CI Workflow
- MMDA AADT Table Extractor
- Js
- Docker Compose Database Config
- MMDA AADT Report Findings
- AADT Corridor & Driver Analysis
- dbt Project Configuration
- PSA Ingestion & Probing
- Platform Specs & Mart Design
- Registered Vehicle Fleet Composition
- Technology Stack & Dependencies
- Platform Architecture & Roadmap
- dbt Marts Schema Definitions
- Dashboard & Reporting Roadmap
- Table 3 AADT Extraction Outputs
- dbt Sources Configuration
- dbt Staging Schema Definitions
- Architecture Sources & Guardrails
- Ingestion Module Documentation
- Orchestration & Warehouse Design
- Table 3 Grid Detection Image
- Project Overview & Known Limitations
- Graphify Knowledge Graph Rules
- va
- chart.umd.min.js
- routes.py
- Zt
- n
- An
- s
- Ns
- tn
- json
- osm_common.py
- dashboard.js
- ws
- bt
- bn
- no
- importlib_util
- jn
- draw
- i
- validate_osm.py
- .notifyPlugins
- Cs
- a
- resolveDataElementOptions
- ho
- bo
- rs
- update
- En
- .parse
- charts.js
- u
- ._generate
- sn
- ji
- updateElements
- ._dataCheck
- save_table_3_bronze.py
- .constructor
- .buildTicks
- Bt
- xo
- .isHorizontal
- .getLabelTimestamps
- .buildOrUpdateControllers
- Fi

## God Nodes (most connected - your core abstractions)
1. `Js` - 72 edges
2. `An` - 63 edges
3. `Ns` - 58 edges
4. `s()` - 43 edges
5. `no` - 36 edges
6. `va` - 31 edges
7. `n()` - 30 edges
8. `o()` - 27 edges
9. `a()` - 25 edges
10. `l()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Zero-Cost Infrastructure Constraint (Free/Open-Source Tools)` --semantically_similar_to--> `Simplicity Principle (Simplest Thing That Works)`  [INFERRED] [semantically similar]
  PH.md → .clinerules/Documentation.md
- `Verify Live Deployment Rule` --semantically_similar_to--> `Roadmap Phase D: End-to-End Validation`  [INFERRED] [semantically similar]
  .clinerules/Documentation.md → road_safety_urban_mobility_remaining_roadmap.md
- `dbt Starter Project README` --conceptually_related_to--> `dbt Analytics Marts (Four Tables)`  [INFERRED]
  road_safety_analytics/README.md → README.md
- `dbt Starter Project README` --conceptually_related_to--> `dbt Core SQL Transformations`  [INFERRED]
  road_safety_analytics/README.md → PH.md
- `OpenStreetMap / Geofabrik Philippines Extract` --semantically_similar_to--> `OpenStreetMap / Geofabrik Road Network Reference`  [INFERRED] [semantically similar]
  PH.md → Final Architecture.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **AADT classification by road type and vehicle type** — mmda_aadt_report_aadt, mmda_aadt_report_circumferential_roads, mmda_aadt_report_radial_roads, mmda_aadt_report_major_thoroughfares, mmda_aadt_report_vehicle_types, mmda_aadt_report_table_2 [EXTRACTED 1.00]
- **dbt Analytical Marts Layer** — docs_end_to_end_validation_mart_annual_crash_trends, docs_end_to_end_validation_mart_aadt_traffic_comparison, docs_end_to_end_validation_mart_road_network_summary, docs_end_to_end_validation_mart_transport_stop_summary, docs_end_to_end_validation_dbt_build [EXTRACTED 1.00]
- **Four Gold Layer Tables** — docs_database_schema_and_tables_status_fact_crash_statistics, docs_database_schema_and_tables_status_fact_aadt_observations, docs_database_schema_and_tables_status_dim_road_segment, docs_database_schema_and_tables_status_dim_transport_stop [EXTRACTED 1.00]
- **Vehicle-type AADT comparisons across Metro Manila corridors (2013 vs 2023)** — page_2_preview_table_3, page_2_preview_table_5, page_2_preview_table_6, page_2_preview_table_7, page_2_preview_aadt_metric [EXTRACTED 1.00]
- **Drivers of motorcycle traffic growth** — page_2_preview_motorcycle_growth, page_2_preview_motorcycle_taxi_services, page_2_preview_ecommerce_deliveries, page_2_preview_table_3 [EXTRACTED 1.00]
- **Source-to-Gold Medallion Pipeline Flow** — final_architecture_psa_openstat_source, final_architecture_mmda_aadt_source, final_architecture_osm_geofabrik_source, final_architecture_python_ingestion, final_architecture_bronze_layer, final_architecture_quality_provenance_gates, final_architecture_silver_layer, final_architecture_gold_warehouse_schema, final_architecture_gold_marts [EXTRACTED 1.00]
- **OSM Bronze Extraction Flow** — docs_osm_ingestion_status_osm_source, docs_osm_ingestion_status_osm_pipeline, docs_osm_ingestion_status_roads_geojson, docs_osm_ingestion_status_transport_stops_geojson, ingestion_osm_validate_osm [EXTRACTED 1.00]
- **Philippine Registered Vehicle Fleet Composition 2013-2023** — table_3_crop_preview_car, table_3_crop_preview_motorcycles, table_3_crop_preview_puj, table_3_crop_preview_pub, table_3_crop_preview_total_fleet [EXTRACTED 1.00]
- **Two- and Three-Wheeler Motorization Surge** — table_3_crop_preview_motorcycles, table_3_crop_preview_tricycles, table_3_crop_preview_motorization_shift, table_3_crop_preview_road_safety_exposure [INFERRED 0.75]
- **Three Core Philippine Data Sources and Their Ingestion Modules** — ph_psa_openstat_source, ph_mmda_aadt_source, ph_osm_geofabrik_source, ingestion_module_documentation_psa_ingestion_module, ingestion_module_documentation_mmda_aadt_extractors, ingestion_module_documentation_osm_ingestion [INFERRED 0.80]
- **MMDA AADT Additivity Guardrail Across Docs** — readme_gold_fact_aadt_observations, readme_mmda_additivity_rule, road_safety_urban_mobility_remaining_roadmap_phase_a_marts, road_safety_urban_mobility_remaining_roadmap_completion_rules [INFERRED 0.85]
- **Decline of Public Utility and Four-Wheeler Fleets** — table_3_crop_preview_car, table_3_crop_preview_puj, table_3_crop_preview_pub, table_3_crop_preview_growth_metric [INFERRED 0.85]
- **Public transport transition: PUV modernization and ride-hailing proliferation** — page_2_preview_puv_modernization_program, page_2_preview_ride_hailing_services, page_2_preview_motorcycle_taxi_services, page_2_preview_table_4 [INFERRED 0.85]
- **Table 3 AADT Extraction with Word Coordinates** — ingestion_mmda_table_3_extract_output_table_3_aadt_by_vehicle_type_overall, ingestion_mmda_table_3_words_output_table_3_word_coordinates, ingestion_mmda_table_3_extract_output_aadt, ingestion_mmda_table_3_extract_output_mmda [INFERRED 0.85]
- **Table Grid Detection and Data Extraction Flow** — table_3_grid_detection_grid_detection_overlay, table_3_grid_detection_table_3, table_3_grid_detection_vehicle_type, table_3_grid_detection_2013_2023_comparison, table_3_grid_detection_growth_decline [INFERRED 0.85]

## Communities (78 total, 19 thin omitted)

### Community 0 - "extract_metro_manila.py"
Cohesion: 0.11
Nodes (11): main(), existing_outputs_valid(), extract(), GeoJSONWriter, main(), MetroManilaExtractor, _osmium_version(), _write_summary() (+3 more)

### Community 1 - "Silver MMDA Processing"
Cohesion: 0.06
Nodes (46): OSM Ingestion Pipeline (pyosmium), OpenStreetMap / Geofabrik Philippines PBF Source, Metro Manila roads.geojson, Metro Manila Study Area Bounding Box, Metro Manila transport_stops.geojson, Silver Normalization Rules, pandas and pyarrow Dependencies, Silver Parquet Layer (+38 more)

### Community 2 - "pathlib"
Cohesion: 0.16
Nodes (9): group_words_by_row(), inspect_table_3_words(), inspect_page_2(), inspect_table_1(), inspect_table_2(), inspect_table_3(), validate_table_1(), to_number() (+1 more)

### Community 3 - "Warehouse DDL & PSA Probing"
Cohesion: 0.09
Nodes (28): DDL Reproducibility Proof (Scratch Database), test_api_request(), apply_ddl(), create_database_engine(), main(), verify_schema(), clean_value(), create_database_engine() (+20 more)

### Community 4 - "Schema Status & Validation Docs"
Cohesion: 0.05
Nodes (38): analytics Schema (Planned dbt Layer), gold.dim_road_segment, gold.dim_transport_stop, gold.fact_aadt_observations, gold.fact_crash_statistics, Gold Schema, dbt build, ingestion_manifest_*.json (+30 more)

### Community 5 - "dbt Validation CI Workflow"
Cohesion: 0.07
Nodes (28): runs-on, services, steps, DBT_PROFILES_DIR, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, jobs (+20 more)

### Community 6 - "MMDA AADT Table Extractor"
Cohesion: 0.12
Nodes (11): _collect_candidates(), extract_rows(), _load_records(), _normalize(), _row_candidates(), _pct_match(), save_table_bronze(), _solve() (+3 more)

### Community 7 - "Js"
Cohesion: 0.06
Nodes (9): Ae(), buildTicks(), d(), Ie(), init(), Js, po(), Xs() (+1 more)

### Community 8 - "Docker Compose Database Config"
Cohesion: 0.11
Nodes (18): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, container_name (+10 more)

### Community 9 - "MMDA AADT Report Findings"
Cohesion: 0.19
Nodes (19): Annual Average Daily Traffic (AADT), AADT Growth, 2013-2023 (43.4%), Aurora Boulevard, Cars, Circumferential Roads, Commonwealth Avenue, Department of Public Works and Highways (DPWH), EDSA (+11 more)

### Community 10 - "AADT Corridor & Driver Analysis"
Cohesion: 0.25
Nodes (18): Annual Average Daily Traffic (AADT), Commonwealth Avenue, E-commerce delivery growth, EDSA, MMDA traffic monitoring data, Motorcycle AADT growth (286.5%, 2013–2023), Motorcycle ride-hailing / taxi services (Angkas, Joyride, Move It), Page 2: MMDA AADT by Vehicle Type and Purpose (2013–2023) (+10 more)

### Community 11 - "dbt Project Configuration"
Cohesion: 0.12
Nodes (16): analysis-paths, clean-targets, macro-paths, +materialized, model-paths, models, road_safety_analytics, name (+8 more)

### Community 12 - "PSA Ingestion & Probing"
Cohesion: 0.24
Nodes (8): PSA Seven-Year Crash Series (2018-2024), PSA Seven-Year Extraction Configuration, build_payload(), request_psa_data(), run_ingestion(), save_raw_data(), inspect_metadata(), test_csv_request()

### Community 13 - "Platform Specs & Mart Design"
Cohesion: 0.19
Nodes (11): dbt Core SQL Transformations, Proposed Warehouse Model (Facts, Dimensions, Spatial Tables), dbt Analytics Marts (Four Tables), Bronze-Silver-Gold-dbt Pipeline, gold.dim_road_segment, gold.dim_transport_stop, gold.fact_aadt_observations, gold.fact_crash_statistics (+3 more)

### Community 14 - "Registered Vehicle Fleet Composition"
Cohesion: 0.32
Nodes (13): Car (1,739,180 to 1,700,890), Growth / (Decline) in Volume and Percent, Motorcycles (433,340 to 1,674,646), Shift from Public/Private Four-Wheeler Fleet to Two- and Three-Wheelers, PUB - Public Utility Bus (36,551 to 21,107), PUJ - Public Utility Jeepney (193,221 to 95,659), Fleet Composition as Road-Safety Exposure Baseline, Table 3: Registered Motor Vehicles by Type, 2013 vs 2023 (+5 more)

### Community 15 - "Technology Stack & Dependencies"
Cohesion: 0.18
Nodes (9): Docker Compose Local Runtime, DuckDB Local Analytical Processing, GitHub Actions CI Checks, PostgreSQL + PostGIS Warehouse, Python Ingestion and Processing, Technology Stack (Free and Open-Source Local Stack), Ingestion Runtime Dependencies, Silver Processing Dependencies (pandas, pyarrow) (+1 more)

### Community 16 - "Platform Architecture & Roadmap"
Cohesion: 0.27
Nodes (9): Bronze Immutable Source Snapshots, OpenStreetMap Bronze Ingestion, BusMaps Optional Source (Excluded as Core Dependency), Data Quality, Reliability and Monitoring Plan, 12-Phase Development Roadmap and Completion Criteria, Medallion Architecture (Bronze/Silver/Gold Data Lake), OpenStreetMap / Geofabrik Philippines Extract, Philippine Road Safety & Urban Mobility Data Platform Specification (+1 more)

### Community 17 - "dbt Marts Schema Definitions"
Cohesion: 0.20
Nodes (9): data_tests, description, name, accepted_values, models, columns, description, name (+1 more)

### Community 18 - "Dashboard & Reporting Roadmap"
Cohesion: 0.22
Nodes (8): Gold Business-Facing Marts, Power BI Desktop Dashboard (Planned), Power BI Dashboard Plan (Four Dashboards), reporting/dashboard_queries.sql, Roadmap Phase C: dbt Documentation and Lineage, Roadmap Phase D: End-to-End Validation, Roadmap Phase E: Documentation, Roadmap Phase F: Reporting / Dashboard

### Community 19 - "Table 3 AADT Extraction Outputs"
Cohesion: 0.33
Nodes (9): Average Annual Daily Traffic (AADT), MMDA (Source), Motorcycles (Vehicle Type), Table 3: AADT by Vehicle Type (Overall), Table 6 (Referenced Comparison Table), Tricycles (Vehicle Type), Motorcycles (Word Coordinate Entry), Table 3 Word Coordinates (+1 more)

### Community 20 - "dbt Sources Configuration"
Cohesion: 0.22
Nodes (8): sources, description, name, schema, tables, description, name, version

### Community 21 - "dbt Staging Schema Definitions"
Cohesion: 0.22
Nodes (8): data_tests, name, accepted_values, models, columns, description, name, version

### Community 22 - "Architecture Sources & Guardrails"
Cohesion: 0.32
Nodes (7): MMDA AADT PDF Traffic Volume Statistics (2013 vs 2023), OpenStreetMap / Geofabrik Road Network Reference, Philippine Road Safety & Urban Mobility Platform Architecture (Metro Manila Pilot), PSA OpenSTAT Road Crash Statistics 2018-2024, Python Ingestion Extractors (PSA, MMDA, OSM), MMDA AADT Publication Source (2013-2023), PSA OpenSTAT Road Crash Statistics Source

### Community 23 - "Ingestion Module Documentation"
Cohesion: 0.39
Nodes (7): build_payload(), Ingestion Runner and Manifest (run_ingestion.py), MMDA AADT Tables 1-7 Extractors and Validators, PSA Ingestion Module (Extract_psa.py), request_psa_data(), run_ingestion(), save_raw_data()

### Community 24 - "Orchestration & Warehouse Design"
Cohesion: 0.40
Nodes (6): Apache Airflow Orchestration (Planned), dbt Staging and Analytical Models (Planned), PostgreSQL + PostGIS Gold Schema, Quality and Provenance Gates, Silver Normalized Parquet Datasets, Apache Airflow Orchestration Plan

### Community 25 - "Table 3 Grid Detection Image"
Cohesion: 0.40
Nodes (6): 2013 vs 2023 Vehicle Count Comparison, Grid/Table Structure Detection Overlay (circles at intersections, cell bounding boxes), Growth/Decline (Volume and %), Insight: Motorcycles Grew 286.5% (+1,241,306) While PUJs and PUBs Declined, Table 3: Registered Vehicles by Type (2013 vs 2023), Vehicle Type Rows (Car, PUJ, PUB, Truck, Trailer, Motorcycles, Tricycles, Total)

### Community 26 - "Project Overview & Known Limitations"
Cohesion: 0.40
Nodes (3): PSA Error 525 (Cloudflare Connection Issue), End-to-End Pipeline Runner (run_pipeline.ps1), Philippine Road Safety & Urban Mobility Data Platform README

### Community 29 - "va"
Cohesion: 0.06
Nodes (16): _a(), Ci(), Eo, f(), generateLabels(), gs(), Hs, initialize() (+8 more)

### Community 30 - "chart.umd.min.js"
Cohesion: 0.04
Nodes (26): aa(), afterDatasetsUpdate(), an(), at(), beforeLayout(), cn(), destroy(), getCenterPoint() (+18 more)

### Community 31 - "routes.py"
Cohesion: 0.06
Nodes (19): aadt_comparison(), _as_share_rows(), crash_trends(), _error(), _group_sums(), overview(), road_network(), _settings() (+11 more)

### Community 32 - "Zt"
Cohesion: 0.07
Nodes (13): ce(), de, he(), It(), kt(), mt(), Qs, qt() (+5 more)

### Community 33 - "n"
Cohesion: 0.10
Nodes (24): b(), ca(), Do(), e(), ei(), g(), gi(), ha (+16 more)

### Community 35 - "s"
Cohesion: 0.12
Nodes (22): _calculateBarIndexPixels(), De(), Fn(), _getRuler(), _getStackCount(), _getStackIndex(), _getStacks(), Gn() (+14 more)

### Community 36 - "Ns"
Cohesion: 0.13
Nodes (3): As(), Ns, g()

### Community 38 - "json"
Cohesion: 0.19
Nodes (9): save_table_1_bronze(), save_table_2_bronze(), inspect_response(), build_manifest(), collect_outputs(), _describe_output(), main(), print_summary() (+1 more)

### Community 39 - "osm_common.py"
Cohesion: 0.25
Nodes (12): _build_metadata(), download_pbf(), find_latest_pbf(), iso_now(), local_now(), relative_to_project(), retrieval_date_for(), retrieval_dir() (+4 more)

### Community 40 - "dashboard.js"
Cohesion: 0.33
Nodes (18): colorForPct(), el(), getJson(), kpiCard(), loadAll(), makeTable(), renderAadt(), renderAadtFiltered() (+10 more)

### Community 41 - "ws"
Cohesion: 0.14
Nodes (11): be(), ct(), ge(), ms(), pe(), ps(), _s(), vs() (+3 more)

### Community 43 - "bn"
Cohesion: 0.15
Nodes (4): bn, dn(), pn(), un()

### Community 44 - "no"
Cohesion: 0.15
Nodes (3): eo(), no, nt()

### Community 45 - "importlib_util"
Cohesion: 0.17
Nodes (10): to_number(), validate_table_3(), to_number(), validate_table_4(), to_number(), validate_table_5(), to_number(), validate_table_6() (+2 more)

### Community 47 - "draw"
Cohesion: 0.14
Nodes (13): ao(), draw(), Ee(), hi(), Le(), lo(), Ni(), Re() (+5 more)

### Community 48 - "i"
Cohesion: 0.16
Nodes (15): beforeDatasetDraw(), beforeDatasetsDraw(), beforeDraw(), da(), ea(), fa(), fs(), ga() (+7 more)

### Community 49 - "validate_osm.py"
Cohesion: 0.31
Nodes (9): bbox_polygon(), latest_extract_dir(), latest_metadata(), main(), validate(), validate_known_roads(), validate_roads(), validate_stops() (+1 more)

### Community 52 - "a"
Cohesion: 0.23
Nodes (4): a(), determineDataLimits(), Di(), ko

### Community 53 - "resolveDataElementOptions"
Cohesion: 0.24
Nodes (4): getLabelAndValue(), getMaxOverflow(), $n, resolveDataElementOptions()

### Community 54 - "ho"
Cohesion: 0.19
Nodes (11): ho(), inRange(), inXRange(), inYRange(), K(), la(), li(), oo() (+3 more)

### Community 55 - "bo"
Cohesion: 0.18
Nodes (3): bo, ne(), numeric()

### Community 57 - "update"
Cohesion: 0.20
Nodes (10): addElements(), es(), is(), ns(), os(), pt(), Qi(), ss() (+2 more)

### Community 60 - "charts.js"
Cohesion: 0.51
Nodes (9): bar(), destroy(), doughnut(), getCanvas(), groupedHorizontalBar(), line(), merge(), render() (+1 more)

### Community 62 - "._generate"
Cohesion: 0.24
Nodes (7): Bo(), buildLookupTable(), et(), _generate(), _getTimestampsForTable(), initOffsets(), zo()

### Community 63 - "sn"
Cohesion: 0.33
Nodes (3): nn(), on(), sn

### Community 64 - "ji"
Cohesion: 0.31
Nodes (9): ai(), dataset(), _e(), index(), ji(), nearest(), q(), ve() (+1 more)

### Community 65 - "updateElements"
Cohesion: 0.33
Nodes (4): Bn(), _calculateBarValuePixels(), Ls(), updateElements()

### Community 68 - "save_table_3_bronze.py"
Cohesion: 0.46
Nodes (5): extract_table_3_rows(), parse_num(), save_table_3_bronze(), to_number(), validate_rows()

### Community 69 - ".constructor"
Cohesion: 0.33
Nodes (5): dt(), fe(), ks(), Sn(), wn()

### Community 70 - ".buildTicks"
Cohesion: 0.29
Nodes (5): H(), j(), mo(), vo(), wo()

### Community 71 - "Bt"
Cohesion: 0.38
Nodes (6): Bt(), Ft(), Gt(), jt(), vt(), zt()

### Community 76 - "Fi"
Cohesion: 0.40
Nodes (3): Bi(), Fi(), zi()

## Knowledge Gaps
- **40 isolated node(s):** `OpenStreetMap / Geofabrik Philippines PBF Source`, `Commonwealth Avenue`, `PSA Seven-Year Crash Series (2018-2024)`, `gold.dim_road_segment`, `gold.dim_transport_stop` (+35 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 319 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Js` connect `Js` to `xo`, `no`, `.getPixelForDecimal`, `a`, `bo`, `chart.umd.min.js`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `s()` (e.g. with `ho()` and `ii()`) actually correct?**
  _`s()` has 13 INFERRED edges - model-reasoned connections that need verification._
- **What connects `OpenStreetMap / Geofabrik Philippines PBF Source`, `Commonwealth Avenue`, `PSA Seven-Year Crash Series (2018-2024)` to the rest of the system?**
  _40 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `extract_metro_manila.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10695187165775401 - nodes in this community are weakly interconnected._
- **Why does `Ns` connect `Ns` to `n`, `._dataCheck`, `updateElements`, `.getDataset`, `jn`, `a`, `resolveDataElementOptions`, `.parse`, `chart.umd.min.js`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Should `Silver MMDA Processing` be split into smaller, more focused modules?**
  _Cohesion score 0.056943056943056944 - nodes in this community are weakly interconnected._
- **Why does `An` connect `An` to `s`, `.constructor`, `tn`, `Js`, `bt`, `.buildOrUpdateControllers`, `draw`, `.notifyPlugins`, `u`, `chart.umd.min.js`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._