# Philippine Road Safety & Urban Mobility Data Platform

**Project type:** End-to-end Data Engineering portfolio project\
**Geographic scope:** Metro Manila pilot, Philippines\
**Primary audience:** Junior Data Engineer recruiters, technical
reviewers, data analysts, and business stakeholders\
**Target infrastructure cost:** ₱0 / \$0 using free and open-source
tools, subject to service terms and local hardware capacity\
**Project status:** Proposed --- source validation and environment setup
are the next steps

------------------------------------------------------------------------

## 1. Executive Summary

The **Philippine Road Safety & Urban Mobility Data Platform** is an
end-to-end Data Engineering project designed to collect, preserve,
process, validate, model, and deliver Philippine transportation-related
data.

The initial pilot focuses on Metro Manila. It combines three
complementary data domains:

1.  **Road safety statistics** from the Philippine Statistics Authority
    (PSA) OpenSTAT, sourced from MMDA's Metro Manila Accident Recording
    and Analysis System (MMARAS).
2.  **Traffic volume statistics** from the Metropolitan Manila
    Development Authority (MMDA) Annual Average Daily Traffic (AADT)
    publication.
3.  **Road network and geographic reference data** from OpenStreetMap,
    distributed through Geofabrik.

The platform will use Python for ingestion and processing, a local data
lake with Bronze/Silver/Gold layers, PostgreSQL with PostGIS for
analytical storage and spatial data, dbt Core for SQL transformations
and testing, Apache Airflow for workflow orchestration, Docker for
reproducible services, Git/GitHub for version control, and Power BI
Desktop for business intelligence.

The goal is to build a working and explainable data platform---not
merely a collection of tools or a one-off ETL script. The system should
be reproducible on a local computer without paid cloud infrastructure.

## 2. Business Scenario

Imagine a transportation analytics organization that needs a reliable,
centralized view of road safety, traffic volume, and road infrastructure
in Metro Manila.

Its source information is spread across statistical tables, government
publications, and geographic datasets. Analysts need consistent,
documented, validated datasets that can be used for reporting and
historical analysis.

The Data Engineer is responsible for building the data infrastructure
that:

-   Collects data from official and open sources.
-   Preserves source files and ingestion history.
-   Processes inconsistent source formats into structured datasets.
-   Validates completeness, correctness, and consistency.
-   Integrates compatible data domains using defensible keys and
    geographic references.
-   Stores analytical data in a relational warehouse.
-   Automates repeatable pipeline steps.
-   Provides trustworthy data to analysts and business stakeholders.

## 3. Project Objectives

### Technical objectives

-   Build Python ingestion processes for API, CSV/Excel, PDF, and
    geospatial data where supported.
-   Preserve original source files in a raw data layer.
-   Implement Bronze, Silver, and Gold data lake layers.
-   Process columnar data using Parquet and DuckDB.
-   Build a PostgreSQL analytical warehouse with appropriate fact and
    dimension models.
-   Store and query geographic data using PostGIS.
-   Use dbt Core for SQL transformations, tests, documentation, and
    lineage.
-   Use Apache Airflow to coordinate and schedule pipeline tasks.
-   Implement logging, audit records, error handling, retries, and data
    quality checks.
-   Use Docker Compose to make the local environment reproducible.
-   Use GitHub Actions for automated code checks and tests where
    practical.
-   Connect Power BI Desktop to curated warehouse models.

### Business objectives

-   Understand historical road crash trends.
-   Compare crash classifications and severity over time.
-   Analyze available traffic volumes by major thoroughfare and vehicle
    category.
-   Explore the Metro Manila road network and mapped infrastructure.
-   Provide clear indicators and historical comparisons for business
    users.
-   Document data limitations so reports do not imply unsupported
    conclusions.

## 4. Scope

### Included in the initial pilot

-   Metro Manila geographic focus.
-   PSA OpenSTAT road crash statistics, including the available Metro
    Manila road crash table.
-   MMDA AADT historical traffic-volume publication.
-   OpenStreetMap Philippines extract, filtered to the Metro Manila
    study area as appropriate.
-   Batch ingestion and historical snapshots.
-   Local data lake and data warehouse.
-   Data cleaning, transformation, testing, orchestration, monitoring,
    and documentation.
-   Power BI analytical dashboard.

### Not included in the initial pilot

-   Real-time traffic monitoring.
-   Live vehicle GPS tracking.
-   Individual passenger or trip-level records.
-   Actual public transport passenger counts or fare revenue.
-   Exact crash-location mapping unless a suitable geocoded dataset is
    obtained and its use is permitted.
-   Claims about causal relationships between traffic volume and
    crashes.
-   National-scale production deployment.
-   Paid cloud infrastructure or paid commercial datasets.

### Important analytical limitations

The PSA road crash table is aggregated statistical data. It must not be
treated as a record of individual crash events with exact coordinates.

The AADT publication contains historical comparison data and should not
be represented as a continuous daily traffic feed or real-time
congestion measure.

OpenStreetMap represents mapped geographic features. It does not, by
itself, provide observed traffic volume, vehicle speed, congestion, or
crash incidence.

Combining these sources does not automatically establish a statistical
relationship between them. Any comparison must respect geographic
coverage, time period, classification, and granularity.

## 5. Data Sources

### 5.1 PSA OpenSTAT --- Road Crash Statistics

**Organization:** Philippine Statistics Authority (PSA)\
**Portal:** https://openstat.psa.gov.ph/\
**Dataset:** Table 17.9 --- Road Crash Incidents in Metro Manila: 2018
to 2024\
**Dataset page:**
https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB\_\_3S\_\_C17/0081H2BRCI0.px/\
**API documentation:** https://openstat.psa.gov.ph/API-Documentation

The table contains aggregated Metro Manila road crash statistics for the
years 2018--2024. The table is based on MMDA's Metro Manila Accident
Recording and Analysis System (MMARAS).

Potential dimensions and measures, subject to verification against the
live table metadata and API response, include:

-   Year or reporting period.
-   Crash classification.
-   Fatal incidents.
-   Non-fatal injury incidents.
-   Damage-to-property incidents.
-   Other available crash characteristics.

The exact table dimensions, codes, units, footnotes, and values must be
inspected from the live source before schema design. Do not hardcode
assumptions based only on the table title.

**Ingestion approach:**

1.  Inspect the OpenSTAT table metadata and available dimensions.
2.  Read the API documentation and identify the supported query format.
3.  Make a small test request for a limited selection.
4.  Save the raw response and request metadata.
5.  Parse the response into a structured format.
6.  Validate dimensions, periods, units, and values.
7.  Preserve each source retrieval as a versioned raw snapshot.
8.  Build a repeatable ingestion process that respects documented API
    limits.

### 5.2 MMDA Annual Average Daily Traffic (AADT)

**Organization:** Metropolitan Manila Development Authority (MMDA)\
**Publication:** Metropolitan Manila Annual Average Daily Traffic
Statistics: 2013--2023\
**Publisher:** Congressional Policy and Budget Research Department,
House of Representatives\
**Publication link:**
https://cpbrd.congress.gov.ph/wp-content/uploads/2024/10/FF2024-38-Metro-Manila-Annual-Average-Daily-Traffic.pdf

This publication provides historical traffic-volume information for
major thoroughfares and vehicle categories. The report includes
comparisons for 2013 and 2023.

Potential fields to extract, subject to inspection of the PDF tables:

-   Reporting year.
-   Road or thoroughfare name.
-   Road classification or corridor, where available.
-   Vehicle category.
-   Average daily traffic value.
-   Unit and table/source reference.

**Ingestion approach:**

1.  Download and preserve the original PDF.
2.  Record its URL, retrieval date, publication date, and file checksum.
3.  Inspect the document's pages and tables.
4.  Extract tabular data using suitable Python PDF tools or a controlled
    manual transcription process if necessary.
5.  Compare extracted values with the rendered PDF tables.
6.  Record page number, table title, units, and extraction method for
    traceability.
7.  Store the cleaned data in a structured format.

Because this source is a report, extraction quality must be manually
verified. Do not assume every PDF table can be extracted accurately by
software.

### 5.3 OpenStreetMap / Geofabrik --- Road Network and Geographic Data

**Project:** OpenStreetMap (OSM)\
**Website:** https://www.openstreetmap.org/\
**Geofabrik Philippines extract:**
https://download.geofabrik.de/asia/philippines/index.html\
**License:** Open Database License (ODbL), subject to its terms.

OpenStreetMap provides geographic features that may include:

-   Roads and road classifications.
-   Road names and reference tags.
-   Geographic coordinates and geometries.
-   Intersections and related mapped infrastructure.
-   Public transport stops and other mapped features where contributors
    have mapped them.

**Ingestion approach:**

1.  Download the Philippines extract in PBF format.
2.  Record retrieval date, source URL, file size, and checksum.
3.  Filter the extract to the chosen Metro Manila study area.
4.  Extract required features using tools such as `pyrosm` or `osmium`.
5.  Normalize road classifications and relevant tags.
6.  Store spatial outputs in suitable formats such as GeoParquet or load
    them into PostGIS.
7.  Preserve attribution and comply with ODbL requirements.

The source extract is large. Begin with a limited geographic area or a
smaller test extract before processing the full Philippines file.

### 5.4 BusMaps --- Optional, Not a Core Dependency

**Website:** https://busmaps.com/en/philippines\
**Philippines feed listing:**
https://busmaps.com/en/philippines/feedlist

BusMaps is relevant to public transport and GTFS-style routes, stops,
and scheduled trips. However, its standard API terms and bulk-data
access conditions may not permit the persistent storage and historical
archiving required by this project without a separate agreement.

Therefore:

-   Do not use BusMaps as a core ingestion dependency.
-   Do not scrape or persist its API responses contrary to its terms.
-   Revisit it only if an appropriate dataset license or written data
    agreement permits the intended use.
-   Treat any GTFS schedule data as scheduled service information, not
    observed passenger trips or actual vehicle movement.

## 6. Technology Stack

The project targets free and open-source tools, with all initial
services running locally.

  -----------------------------------------------------------------------
  Layer / Responsibility  Technology              Purpose
  ----------------------- ----------------------- -----------------------
  Programming             Python                  Ingestion, processing,
                                                  validation, automation

  API integration         Requests / HTTP client  Retrieve OpenSTAT data

  Tabular processing      Pandas                  Data inspection and
                                                  transformation

  Columnar processing     DuckDB                  Efficient local
                                                  analytical processing

  Data format             Parquet                 Compressed, columnar
                                                  data storage

  Geospatial processing   GeoPandas, pyrosm or    Process OSM features
                          osmium                  

  Spatial database        PostGIS                 Store and query
                                                  geographic data

  Data warehouse          PostgreSQL              Relational analytical
                                                  storage

  SQL transformation      dbt Core                Staging, intermediate,
                                                  and mart models

  Orchestration           Apache Airflow          Schedule and coordinate
                                                  workflows

  Containerization        Docker Compose          Reproducible local
                                                  services

  Version control         Git and GitHub          Track code and
                                                  documentation

  CI checks               GitHub Actions          Automated tests and
                                                  code checks

  BI                      Power BI Desktop        Analytical dashboards

  Testing                 pytest and dbt tests    Validate code and data
  -----------------------------------------------------------------------

### Tool selection principles

-   Prefer a small, working local stack over unnecessary infrastructure.
-   Use PostgreSQL and PostGIS together rather than introducing multiple
    databases without a clear need.
-   Use DuckDB for efficient local file processing; it does not replace
    the warehouse.
-   Use Airflow for orchestration, not as the transformation engine.
-   Use dbt for SQL transformations and model testing.
-   Add Apache Spark, MinIO, or other advanced technologies only if a
    demonstrated requirement justifies them.

### Cost and licensing considerations

The target is zero infrastructure spending, not a guarantee that every
possible usage is free under every circumstance.

-   PostgreSQL, PostGIS, Python, DuckDB, dbt Core, and Apache Airflow
    are open-source.
-   GitHub offers a free tier with usage limits.
-   Power BI Desktop is free, but online sharing and publishing have
    separate licensing requirements.
-   Docker Desktop is free for personal use, education, non-commercial
    open-source projects, and qualifying small businesses under its
    licensing terms; larger organizations may need a paid subscription.
-   OpenStreetMap data is open under ODbL, with attribution and
    share-alike obligations.
-   API usage must comply with the provider's current limits and terms.
-   Local storage, memory, and processing capacity are practical
    constraints.

## 7. Proposed End-to-End Architecture

``` text
                 PHILIPPINE DATA SOURCES
       ┌────────────────┬──────────────────┐
       │ PSA OpenSTAT   │ MMDA AADT PDF    │
       │ API / tables   │ Historical data  │
       └────────┬───────┴─────────┬────────┘
                │                 │
       ┌────────┴─────────────────┴────────┐
       │ OpenStreetMap / Geofabrik         │
       │ Philippines PBF geographic data   │
       └────────────────┬─────────────────┘
                        │
                        ▼
              PYTHON DATA INGESTION
       API • File download • PDF extraction
             Geospatial extraction
                        │
                        ▼
                 BRONZE DATA LAKE
          Original files and raw snapshots
                        │
                        ▼
                 SILVER DATA LAKE
       Cleaned, typed, standardized datasets
                        │
                        ▼
                  GOLD DATA LAYER
          Curated analytical datasets
                        │
                        ▼
             POSTGRESQL + POSTGIS
       Fact tables • Dimensions • Spatial data
                        │
                        ▼
                    DBT CORE
       SQL models • Tests • Documentation
                        │
                        ▼
                POWER BI DESKTOP
           Business intelligence dashboards

       APACHE AIRFLOW coordinates the pipeline.
       DOCKER COMPOSE runs local services.
       GITHUB ACTIONS validates code and tests.
```

### Component responsibilities

-   **Python ingestion:** Connects to sources, downloads files, records
    metadata, and handles source-specific extraction.
-   **Bronze layer:** Retains original source files and raw snapshots
    for reproducibility.
-   **Silver layer:** Contains cleaned, typed, standardized, and
    validated data.
-   **Gold layer:** Contains curated datasets prepared for analytical
    consumption.
-   **DuckDB:** Processes and queries local Parquet datasets
    efficiently.
-   **PostgreSQL/PostGIS:** Stores relational analytical models and
    spatial features.
-   **dbt Core:** Builds SQL models and runs data tests.
-   **Airflow:** Coordinates dependencies, schedules, retries, and
    pipeline runs.
-   **Power BI:** Presents curated analytical outputs to business users.
-   **Docker Compose:** Provides a repeatable local runtime for
    supported services.
-   **GitHub Actions:** Runs automated checks on code changes.

## 8. Data Lake Design

The data lake uses a Medallion Architecture.

### Bronze --- Raw

Purpose: Preserve source data as close to its original form as
practical.

Examples:

``` text
data/
└── bronze/
    ├── psa_openstat/
    │   └── road_crashes/
    │       └── retrieved_at=YYYY-MM-DD/
    ├── mmda/
    │   └── aadt/
    │       └── source_report.pdf
    └── openstreetmap/
        └── philippines/
            └── retrieved_at=YYYY-MM-DD/
                └── philippines-latest.osm.pbf
```

Store source metadata alongside each ingestion, including:

-   Source name and URL.
-   Retrieval timestamp.
-   Source publication or reporting period.
-   File format.
-   File size.
-   Checksum.
-   Ingestion run identifier.
-   Extraction status.

### Silver --- Cleaned

Purpose: Store standardized and quality-checked datasets.

Examples:

-   `road_crashes_clean`
-   `traffic_volume_clean`
-   `road_network_clean`

Potential operations:

-   Standardize column names.
-   Convert numeric values and dates.
-   Normalize categories and road names.
-   Handle missing or suppressed values correctly.
-   Detect duplicates.
-   Validate expected ranges.
-   Preserve source identifiers and provenance.
-   Apply geographic filtering and coordinate reference system checks.

### Gold --- Curated

Purpose: Store datasets that answer defined analytical questions.

Examples:

-   Annual crash indicators by available classification.
-   Traffic volume by road and vehicle category.
-   Road network reference dataset for the study area.
-   Curated reporting tables with documented dimensions and measures.

Gold datasets must not imply that unrelated sources are directly
joinable. Any integration must be based on a documented common key,
geographic matching method, or defensible level of aggregation.

## 9. Proposed Warehouse Model

The final schema will be designed only after inspecting the actual
source structures.

A possible initial model is:

### Dimension tables

-   `dim_date` --- reporting date or year, as supported by the source.
-   `dim_crash_category` --- crash classifications and severity
    categories.
-   `dim_road` --- standardized road names and road identifiers where
    reliable.
-   `dim_vehicle_type` --- vehicle categories used in the AADT report.
-   `dim_geography` --- geographic areas and administrative boundaries
    where available.
-   `dim_source` --- source name, URL, publication, retrieval, and
    provenance details.

### Fact tables

-   `fact_road_crashes` --- aggregated crash measures at the source's
    actual reporting grain.
-   `fact_traffic_volume` --- AADT observations at the road, year, and
    vehicle-category grain supported by the report.

### Spatial tables

-   `road_network` --- road geometries and relevant OpenStreetMap
    attributes.
-   Additional spatial reference tables only if required by the
    analysis.

### Modeling rules

-   Define the grain of every fact table before creating it.
-   Use primary keys and foreign keys where appropriate.
-   Preserve source identifiers and provenance.
-   Do not invent individual event records from aggregated statistics.
-   Distinguish zero from missing, unavailable, suppressed, or not
    applicable values.
-   Document units and reporting periods.
-   Use appropriate indexes and spatial indexes.
-   Avoid joining tables solely because they contain similarly named
    road or location fields.

## 10. Data Engineering Pipeline

The pipeline will be developed incrementally.

### Pipeline A --- PSA road crash statistics

1.  Read source configuration.
2.  Request selected OpenSTAT table data.
3.  Handle HTTP errors, rate limits, and retries.
4.  Save the raw response.
5.  Record ingestion metadata and checksum.
6.  Parse dimensions and measures.
7.  Validate periods, categories, and numeric fields.
8.  Write cleaned Parquet output.
9.  Load or update warehouse staging tables.
10. Build dbt analytical models.
11. Run data quality tests.

### Pipeline B --- MMDA AADT publication

1.  Retrieve the official PDF.
2.  Save the raw PDF and source metadata.
3.  Extract required tables.
4.  Validate extracted values against the original report.
5.  Standardize road and vehicle-category labels.
6.  Record reporting year, units, table, and page provenance.
7.  Write cleaned structured output.
8.  Load the warehouse.
9.  Run transformation and validation tests.

### Pipeline C --- OpenStreetMap

1.  Download the selected Philippines PBF extract.
2.  Record source metadata and checksum.
3.  Filter to the Metro Manila study area.
4.  Extract relevant roads and geographic features.
5.  Normalize tags and road classifications.
6.  Validate geometries and coordinate reference systems.
7.  Store GeoParquet and/or load into PostGIS.
8.  Create appropriate spatial indexes.
9.  Document OSM attribution and licensing.

### Pipeline orchestration

Airflow will coordinate the pipelines through DAGs and task
dependencies.

Potential task sequence:

``` text
start
  |
  +--> ingest_psa
  |
  +--> ingest_mmda
  |
  +--> ingest_osm
          |
          ▼
     validate_raw
          |
          ▼
     transform_silver
          |
          ▼
       build_gold
          |
          ▼
    load_warehouse
          |
          ▼
       dbt_tests
          |
          ▼
      pipeline_audit
          |
          ▼
         finish
```

The actual DAG dependencies will account for independent source
schedules. For example, the PDF pipeline should not need to run every
time an API source is refreshed.

## 11. Data Quality, Reliability, and Monitoring

The platform should treat data quality as a core engineering
responsibility.

### Ingestion checks

-   Source is reachable.
-   HTTP status and response format are valid.
-   Required files exist and are readable.
-   API response contains expected dimensions.
-   File checksums and ingestion identifiers are recorded.
-   Unexpected schema changes are detected.

### Data validation checks

-   Required columns exist.
-   Data types are correct.
-   Reporting periods are valid.
-   Numeric measures follow documented rules.
-   Duplicate records are detected at the defined grain.
-   Category values match expected source definitions.
-   Foreign keys resolve where required.
-   Geographic geometries are valid.
-   Null values are handled according to their meaning.

### Operational monitoring

-   Pipeline run status.
-   Task duration.
-   Rows or records ingested.
-   Records accepted and rejected.
-   Source retrieval timestamp.
-   Last successful ingestion.
-   Failure details and retry count.
-   Data quality test results.

The platform should preserve rejected records or rejection details for
investigation rather than silently discarding problematic data.

## 12. Performance and Optimization

Optimization will follow a working, correct pipeline.

Topics to demonstrate:

-   PostgreSQL `EXPLAIN` and `EXPLAIN ANALYZE`.
-   Index selection based on query patterns.
-   Composite indexes where justified.
-   PostGIS spatial indexes.
-   Parquet column selection and compression.
-   Partitioning by appropriate reporting period or geography when
    useful.
-   DuckDB query optimization for file-based analytics.
-   Incremental processing instead of repeatedly rebuilding unchanged
    datasets.
-   Measuring runtime and storage before and after optimization.

Do not add partitioning, indexes, or distributed processing without a
demonstrated need.

## 13. Power BI Dashboard Plan

Power BI Desktop will connect to curated warehouse models.

### Dashboard 1 --- Executive Overview

Potential KPIs:

-   Total reported road crash incidents for selected periods.
-   Fatal incidents.
-   Non-fatal injury incidents.
-   Damage-to-property incidents.
-   Available traffic-volume indicators.
-   Number of roads represented in the mapped dataset.

KPI definitions must match the source and selected reporting period.

### Dashboard 2 --- Road Safety Analytics

Potential visuals:

-   Annual crash trend.
-   Crash classification breakdown.
-   Severity comparisons.
-   Year-over-year changes.
-   Available crash characteristics.
-   Filters for year and classification.

### Dashboard 3 --- Traffic Volume Analytics

Potential visuals:

-   AADT by major thoroughfare.
-   Traffic volume by vehicle category.
-   2013 versus 2023 comparisons where supported.
-   Road ranking by reported traffic volume.
-   Filters for year, road, and vehicle type.

### Dashboard 4 --- Geospatial Overview

Potential visuals:

-   Metro Manila road network map.
-   Road classification and road-name filters.
-   Selected road infrastructure attributes.
-   Traffic-volume corridor mapping only where road matching is
    sufficiently reliable.

Do not plot aggregated crash totals as exact crash locations.

## 14. GitHub Repository Structure

The following is the target structure. It will evolve as implementation
decisions are validated.

``` text
philippine-road-safety-urban-mobility/
│
├── dags/
│   ├── psa_pipeline.py
│   ├── mmda_pipeline.py
│   └── osm_pipeline.py
│
├── ingestion/
│   ├── psa/
│   ├── mmda/
│   └── osm/
│
├── processing/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── geospatial/
│
├── warehouse/
│   ├── schemas/
│   ├── tables/
│   └── loading/
│
├── dbt_project/
│   ├── models/
│   │   ├── staging/
│   │   ├── intermediate/
│   │   └── marts/
│   ├── tests/
│   └── dbt_project.yml
│
├── data/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── config/
│
├── logs/
│
├── tests/
│   ├── ingestion/
│   ├── processing/
│   └── data_quality/
│
├── dashboard/
│   └── powerbi/
│
├── docs/
│   ├── architecture.md
│   ├── data_dictionary.md
│   ├── data_sources.md
│   ├── warehouse_design.md
│   └── pipeline_documentation.md
│
├── sql/
│
├── docker/
│
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

### Git and data management rules

-   Do not commit `.env` files, passwords, tokens, or credentials.
-   Do not commit large raw datasets or full PBF extracts to GitHub.
-   Use `.gitignore` for local data, logs, virtual environments, and
    generated files.
-   Include small, legally distributable test fixtures where useful.
-   Document how reviewers can obtain the source datasets themselves.
-   Pin or document important dependency versions.
-   Keep source code, configuration templates, and documentation in
    version control.

## 15. Development Roadmap and Completion Criteria

The project will be built in 12 phases. Each phase must have a working
deliverable and validation checkpoint before moving forward.

  -----------------------------------------------------------------------
  Phase                   Work                    Completion criteria
  ----------------------- ----------------------- -----------------------
  1\. Planning and setup  Scope, source           Local environment works
                          validation,             and repository is
                          architecture, tools,    initialized
                          Git                     

  2\. Data ingestion      API, PDF, and PBF       Each source can be
                          retrieval               retrieved and logged
                                                  reproducibly

  3\. Data lake           Bronze, Silver, Gold    Raw and processed files
                          structure               are organized and
                                                  traceable

  4\. Processing          Cleaning and            Repeatable
                          standardization         transformations produce
                                                  validated outputs

  5\. Warehouse           PostgreSQL and PostGIS  Tables, keys,
                                                  constraints, and
                                                  loading work

  6\. dbt                 Staging, intermediate,  Models build and tests
                          marts                   pass

  7\. Airflow             DAGs and dependencies   Pipeline tasks run in
                                                  the correct order

  8\. Quality and         Tests, logs, audit      Failures and data
  monitoring              records                 issues are visible

  9\. Optimization        SQL, Parquet, spatial   Performance
                          queries                 improvements are
                                                  measured

  10\. BI                 Power BI dashboard      Dashboard uses curated
                                                  warehouse data

  11\. Automation         Docker, CI checks,      A reviewer can
                          reproducibility         reproduce the
                                                  environment and run
                                                  checks

  12\. Finalization       Documentation and       Portfolio is complete
                          demonstration           and explainable
  -----------------------------------------------------------------------

## 16. Expected Portfolio Deliverables

At completion, the repository should contain:

-   A documented business problem and project scope.
-   A system architecture diagram.
-   Source inventory and data dictionaries.
-   Python ingestion and processing modules.
-   Reproducible Bronze/Silver/Gold data lake workflows.
-   PostgreSQL and PostGIS warehouse schemas.
-   SQL scripts and dbt models.
-   Airflow DAGs.
-   Automated tests and data quality checks.
-   Logs and ingestion audit records.
-   Docker Compose configuration.
-   GitHub Actions workflow.
-   Power BI dashboard and screenshots.
-   Setup and execution instructions.
-   Known limitations and licensing/attribution documentation.
-   A final project demonstration.

## 17. Skills Demonstrated

  Competency               Project evidence
  ------------------------ -----------------------------------------------
  Python                   Modular ingestion, processing, error handling
  API integration          OpenSTAT requests and response handling
  File engineering         CSV, JSON, PDF, PBF, Parquet
  ETL/ELT                  Multi-source data pipelines
  Data lake                Bronze, Silver, Gold architecture
  SQL                      Data transformation and analytical queries
  Data warehousing         Fact and dimension modeling
  Geospatial engineering   OSM processing and PostGIS
  Orchestration            Airflow DAGs
  Data transformation      dbt models and documentation
  Data quality             Automated validation and tests
  Reliability              Logging, retries, audit trails
  Performance              Query plans, indexes, Parquet optimization
  DevOps fundamentals      Docker and CI/CD
  Business intelligence    Power BI reporting
  Documentation            Reproducible technical documentation

## 18. Implementation Principles and Learning Approach

The project is intended for a learner with intermediate knowledge of
SQL, Python, Excel, and Power BI.

The implementation should be guided step by step. Avoid dumping a
complete system's code before its architecture and data have been
validated.

For every major task, use this teaching sequence:

1.  **Concept:** Explain the technology or engineering principle.
2.  **Business purpose:** Explain why the component is needed.
3.  **Architecture:** Show where it belongs in the system.
4.  **Implementation:** Provide the code, SQL, or configuration.
5.  **Code explanation:** Explain the important logic and decisions.
6.  **Execution:** Give precise steps to run it.
7.  **Validation:** Verify output and troubleshoot errors.
8.  **Checkpoint:** Confirm the deliverable before proceeding.

Prioritize a complete, correct, reproducible system over unnecessary
complexity. Introduce advanced tools only when they solve a real problem
in the project.

## 19. Immediate Next Steps --- Phase 1

Do not begin by writing all pipeline code. First validate the actual
data and local environment.

1.  Confirm the operating system, available RAM, disk space, and
    installed tools.
2.  Check Python, Git, VS Code, and Docker Desktop availability.
3.  Create the GitHub repository and local project directory.
4.  Inspect the PSA OpenSTAT table metadata and API documentation.
5.  Make a small test API request and save the raw response.
6.  Download and inspect the MMDA AADT PDF.
7.  Inspect the Geofabrik Philippines extract size and determine a
    practical Metro Manila extraction approach.
8.  Record source schemas, reporting periods, units, geographic
    coverage, and licensing.
9.  Create the initial architecture and data-source documentation.
10. Finalize the first ingestion design only after these checks.

### Phase 1 exit criteria

Phase 1 is complete when:

-   The local development environment is verified.
-   The repository exists with an initial structure.
-   All three core sources have been inspected.
-   At least one small test retrieval or download has been validated for
    each source.
-   The actual source fields, units, periods, and limitations are
    documented.
-   The initial architecture and storage plan are approved.

------------------------------------------------------------------------

## 20. Source Links and References

The following are the project's starting source references. Recheck
availability, data contents, update schedules, API behavior, and
licensing during implementation because external sources can change.

### Government and statistical sources

-   PSA OpenSTAT: https://openstat.psa.gov.ph/
-   PSA Metro Manila road crash table:
    https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB\_\_3S\_\_C17/0081H2BRCI0.px/
-   PSA OpenSTAT API documentation:
    https://openstat.psa.gov.ph/API-Documentation
-   MMDA AADT report (2013--2023):
    https://cpbrd.congress.gov.ph/wp-content/uploads/2024/10/FF2024-38-Metro-Manila-Annual-Average-Daily-Traffic.pdf

### Geospatial and optional transit sources

-   OpenStreetMap: https://www.openstreetmap.org/
-   Geofabrik Philippines extract:
    https://download.geofabrik.de/asia/philippines/index.html
-   OpenStreetMap copyright and license:
    https://www.openstreetmap.org/copyright
-   BusMaps Philippines: https://busmaps.com/en/philippines
-   BusMaps Philippines feed listing:
    https://busmaps.com/en/philippines/feedlist

### Technology documentation

-   Python: https://www.python.org/
-   PostgreSQL: https://www.postgresql.org/
-   PostGIS: https://postgis.net/
-   DuckDB: https://duckdb.org/
-   Apache Airflow: https://airflow.apache.org/
-   dbt documentation: https://docs.getdbt.com/
-   Docker: https://www.docker.com/
-   GitHub Actions: https://docs.github.com/en/actions
-   Power BI: https://powerbi.microsoft.com/

------------------------------------------------------------------------

## Project Status

**Current status:** Proposed; Phase 1 not yet completed.

**Next action:** Validate the local environment and the three selected
Philippine data sources before implementing ingestion.

**Core project rule:** Build a reliable, documented, reproducible Data
Engineering ecosystem using real Philippine data and free/open-source
tools, while respecting source limitations and licenses.
