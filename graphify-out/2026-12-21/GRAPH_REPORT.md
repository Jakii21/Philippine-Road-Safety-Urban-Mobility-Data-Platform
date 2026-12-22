# Graph Report - Philippine Road Safety & Urban Mobility Data Platform  (2026-12-20)

## Corpus Check
- 132 files · ~74,429 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 39 file(s) not represented in the graph (top: .csv 28, (none) 7, .parquet 4)
- WARNING: 39 of 171 files seen (23%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 569 nodes · 1075 edges · 29 communities (27 shown, 2 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 72 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OSM PBF Download Scripts
- Silver MMDA Processing
- MMDA Table 3 Extraction Tests
- Warehouse DDL & PSA Probing
- Schema Status & Validation Docs
- dbt Validation CI Workflow
- MMDA AADT Table Extractor
- Pipeline Recovery & PSA Docs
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

## God Nodes (most connected - your core abstractions)
1. `extract()` - 23 edges
2. `download_pbf()` - 16 edges
3. `Page 2: MMDA AADT by Vehicle Type and Purpose (2013–2023)` - 13 edges
4. `sha256_file()` - 12 edges
5. `validate()` - 12 edges
6. `build_vehicle_tables()` - 11 edges
7. `read_metadata()` - 11 edges
8. `Philippine Road Safety & Urban Mobility Data Platform Specification` - 11 edges
9. `Technology Stack (Free and Open-Source Local Stack)` - 11 edges
10. `relative_to_project()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `Zero-Cost Infrastructure Constraint (Free/Open-Source Tools)` --semantically_similar_to--> `Simplicity Principle (Simplest Thing That Works)`  [INFERRED] [semantically similar]
  PH.md → .clinerules/Documentation.md
- `Verify Live Deployment Rule` --semantically_similar_to--> `Roadmap Phase D: End-to-End Validation`  [INFERRED] [semantically similar]
  .clinerules/Documentation.md → road_safety_urban_mobility_remaining_roadmap.md
- `dbt Starter Project README` --conceptually_related_to--> `dbt Analytics Marts (Four Tables)`  [INFERRED]
  road_safety_analytics/README.md → README.md
- `graphify Skill` --conceptually_related_to--> `graphify Knowledge Graph Workflow`  [INFERRED]
  .claude/CLAUDE.md → CLAUDE.md
- `graphify Knowledge Graph Workflow` --conceptually_related_to--> `Documentation Per Phase Rule`  [INFERRED]
  CLAUDE.md → .clinerules/Documentation.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Source-to-Gold Medallion Pipeline Flow** — final_architecture_psa_openstat_source, final_architecture_mmda_aadt_source, final_architecture_osm_geofabrik_source, final_architecture_python_ingestion, final_architecture_bronze_layer, final_architecture_quality_provenance_gates, final_architecture_silver_layer, final_architecture_gold_warehouse_schema, final_architecture_gold_marts [EXTRACTED 1.00]
- **MMDA AADT Additivity Guardrail Across Docs** — readme_gold_fact_aadt_observations, readme_mmda_additivity_rule, road_safety_urban_mobility_remaining_roadmap_phase_a_marts, road_safety_urban_mobility_remaining_roadmap_completion_rules [INFERRED 0.85]
- **Three Core Philippine Data Sources and Their Ingestion Modules** — ph_psa_openstat_source, ph_mmda_aadt_source, ph_osm_geofabrik_source, ingestion_module_documentation_psa_ingestion_module, ingestion_module_documentation_mmda_aadt_extractors, ingestion_module_documentation_osm_ingestion [INFERRED 0.80]
- **Four Gold Layer Tables** — docs_database_schema_and_tables_status_fact_crash_statistics, docs_database_schema_and_tables_status_fact_aadt_observations, docs_database_schema_and_tables_status_dim_road_segment, docs_database_schema_and_tables_status_dim_transport_stop [EXTRACTED 1.00]
- **dbt Analytical Marts Layer** — docs_end_to_end_validation_mart_annual_crash_trends, docs_end_to_end_validation_mart_aadt_traffic_comparison, docs_end_to_end_validation_mart_road_network_summary, docs_end_to_end_validation_mart_transport_stop_summary, docs_end_to_end_validation_dbt_build [EXTRACTED 1.00]
- **OSM Bronze Extraction Flow** — docs_osm_ingestion_status_osm_source, docs_osm_ingestion_status_osm_pipeline, docs_osm_ingestion_status_roads_geojson, docs_osm_ingestion_status_transport_stops_geojson, ingestion_osm_validate_osm [EXTRACTED 1.00]
- **Table 3 AADT Extraction with Word Coordinates** — ingestion_mmda_table_3_extract_output_table_3_aadt_by_vehicle_type_overall, ingestion_mmda_table_3_words_output_table_3_word_coordinates, ingestion_mmda_table_3_extract_output_aadt, ingestion_mmda_table_3_extract_output_mmda [INFERRED 0.85]
- **AADT classification by road type and vehicle type** — mmda_aadt_report_aadt, mmda_aadt_report_circumferential_roads, mmda_aadt_report_radial_roads, mmda_aadt_report_major_thoroughfares, mmda_aadt_report_vehicle_types, mmda_aadt_report_table_2 [EXTRACTED 1.00]
- **Vehicle-type AADT comparisons across Metro Manila corridors (2013 vs 2023)** — page_2_preview_table_3, page_2_preview_table_5, page_2_preview_table_6, page_2_preview_table_7, page_2_preview_aadt_metric [EXTRACTED 1.00]
- **Drivers of motorcycle traffic growth** — page_2_preview_motorcycle_growth, page_2_preview_motorcycle_taxi_services, page_2_preview_ecommerce_deliveries, page_2_preview_table_3 [EXTRACTED 1.00]
- **Public transport transition: PUV modernization and ride-hailing proliferation** — page_2_preview_puv_modernization_program, page_2_preview_ride_hailing_services, page_2_preview_motorcycle_taxi_services, page_2_preview_table_4 [INFERRED 0.85]
- **Philippine Registered Vehicle Fleet Composition 2013-2023** — table_3_crop_preview_car, table_3_crop_preview_motorcycles, table_3_crop_preview_puj, table_3_crop_preview_pub, table_3_crop_preview_total_fleet [EXTRACTED 1.00]
- **Decline of Public Utility and Four-Wheeler Fleets** — table_3_crop_preview_car, table_3_crop_preview_puj, table_3_crop_preview_pub, table_3_crop_preview_growth_metric [INFERRED 0.85]
- **Two- and Three-Wheeler Motorization Surge** — table_3_crop_preview_motorcycles, table_3_crop_preview_tricycles, table_3_crop_preview_motorization_shift, table_3_crop_preview_road_safety_exposure [INFERRED 0.75]
- **Table Grid Detection and Data Extraction Flow** — table_3_grid_detection_grid_detection_overlay, table_3_grid_detection_table_3, table_3_grid_detection_vehicle_type, table_3_grid_detection_2013_2023_comparison, table_3_grid_detection_growth_decline [INFERRED 0.85]

## Communities (29 total, 2 thin omitted)

### Community 0 - "OSM PBF Download Scripts"
Cohesion: 0.06
Nodes (39): _build_metadata(), download_pbf(), main(), existing_outputs_valid(), extract(), GeoJSONWriter, main(), MetroManilaExtractor (+31 more)

### Community 1 - "Silver MMDA Processing"
Cohesion: 0.08
Nodes (30): export_silver_datasets(), inspect_silver_values(), append(), build_mmda_silver(), build_table_1(), build_table_2(), build_table_4(), build_vehicle_tables() (+22 more)

### Community 2 - "MMDA Table 3 Extraction Tests"
Cohesion: 0.07
Nodes (26): group_words_by_row(), inspect_table_3_words(), inspect_page_2(), inspect_table_1(), inspect_table_2(), inspect_table_3(), save_table_1_bronze(), save_table_2_bronze() (+18 more)

### Community 3 - "Warehouse DDL & PSA Probing"
Cohesion: 0.09
Nodes (28): DDL Reproducibility Proof (Scratch Database), test_api_request(), apply_ddl(), create_database_engine(), main(), verify_schema(), clean_value(), create_database_engine() (+20 more)

### Community 4 - "Schema Status & Validation Docs"
Cohesion: 0.07
Nodes (30): analytics Schema (Planned dbt Layer), gold.dim_road_segment, gold.dim_transport_stop, gold.fact_aadt_observations, Gold Schema, mart_aadt_traffic_comparison, mart_road_network_summary, mart_transport_stop_summary (+22 more)

### Community 5 - "dbt Validation CI Workflow"
Cohesion: 0.07
Nodes (28): runs-on, services, steps, DBT_PROFILES_DIR, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, jobs (+20 more)

### Community 6 - "MMDA AADT Table Extractor"
Cohesion: 0.12
Nodes (11): _collect_candidates(), extract_rows(), _load_records(), _normalize(), _row_candidates(), _pct_match(), save_table_bronze(), _solve() (+3 more)

### Community 7 - "Pipeline Recovery & PSA Docs"
Cohesion: 0.10
Nodes (24): gold.fact_crash_statistics, dbt build, ingestion_manifest_*.json, mart_annual_crash_trends, PSA OpenSTAT API HTTP 525 Limitation, End-to-End Validation Record, dbt-validation.yml CI Workflow, dbt build Step (+16 more)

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

## Knowledge Gaps
- **40 isolated node(s):** `graphify Skill`, `BusMaps Optional Source (Excluded as Core Dependency)`, `Python Ingestion and Processing`, `DuckDB Local Analytical Processing`, `Docker Compose Local Runtime` (+35 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 161 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Gold Schema` connect `Schema Status & Validation Docs` to `Pipeline Recovery & PSA Docs`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `extract()` (e.g. with `.abort()` and `.close()`) actually correct?**
  _`extract()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify Skill`, `BusMaps Optional Source (Excluded as Core Dependency)`, `Python Ingestion and Processing` to the rest of the system?**
  _40 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `OSM PBF Download Scripts` be split into smaller, more focused modules?**
  _Cohesion score 0.06347340581839553 - nodes in this community are weakly interconnected._
- **Why does `001_create_gold_schema.sql DDL` connect `Schema Status & Validation Docs` to `Warehouse DDL & PSA Probing`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `Silver MMDA Processing` be split into smaller, more focused modules?**
  _Cohesion score 0.08135593220338982 - nodes in this community are weakly interconnected._
- **Why does `Silver Parquet Layer` connect `Pipeline Recovery & PSA Docs` to `Silver MMDA Processing`, `Schema Status & Validation Docs`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._