# Senior Software Architect & Code Reviewer — End-to-End Audit

**Project:** Philippine Road Safety & Urban Mobility Data Platform  
**Repository:** `C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform`  
**Date:** 2026-12-24  
**Scope:** Full codebase audit — ingestion, processing, warehouse, dbt, reporting, configuration, and generated artifacts.

---

## 1. End-to-End Architecture Flowchart

```mermaid
flowchart TD
    %% Triggers
    A[["Manual trigger / CI /<br/>pipeline/run_pipeline.ps1"]] --> B["Docker Compose<br/>PostgreSQL 16 + PostGIS"]
    
    %% Layer 1 - Ingestion (Bronze)
    B --> C["ingestion/run_ingestion.py<br/>manifest runner"]
    C --> C1["MMDA extractors<br/>extract_aadt_tables.py<br/>(PDF word-token reconstruction)"]
    C --> C2["OSM extractor<br/>ingestion/osm/run_osm_ingestion.py<br/>(PBF → GeoJSON)"]
    C --> C3["PSA extractor<br/>Extract_psa.py<br/>(blocked: HTTP 525)"]
    C --> C4["Validators<br/>validate_table_*.py / validate_osm.py"]
    C --> D["data/bronze/<br/>CSV + JSON manifests + GeoJSON + PBF"]
    
    %% Layer 2 - Silver
    D --> E["processing/silver/run_silver.py"]
    E --> E1["build_silver_psa.py<br/>wide → tidy parquet"]
    E --> E2["build_silver_mmda.py<br/>unify Tables 1-7<br/>re-verify growth math"]
    E --> E3["build_silver_osm.py<br/>GeoJSON → typed parquet<br/>streaming ijson"]
    E --> F["data/silver/<br/>parquet + SHA-256 manifest"]
    
    %% Layer 3 - Gold
    F --> G["warehouse/ddl/apply_gold_ddl.py<br/>Create gold.* schema (idempotent)"]
    G --> G1["warehouse/loading/load_psa_crash_statistics.py"]
    G --> G2["warehouse/loading/load_mmda_aadt_observations.py"]
    G --> G3["warehouse/loading/load_osm_dimensions.py<br/>batched INSERT + ST_GeomFromText"]
    G1 --> H["PostgreSQL gold.* tables<br/>7 / 79 / 218,966 / 5,139 rows"]
    G2 --> H
    G3 --> H
    
    %% Layer 4 - dbt
    H --> I["road_safety_analytics/ (dbt Core)"]
    I --> I1["staging views<br/>analytics.stg_* (materialized=view)"]
    I --> I2["marts tables<br/>analytics.mart_* (materialized=table)"]
    I --> I3["tests<br/>structural + singular reconciliation"]
    
    %% Layer 5 - Reporting
    I2 --> J["reporting/dashboard_queries.sql<br/>read-only SQL"]
    J --> K["reporting/dashboard/<br/>Flask + psycopg + Chart.js"]
    K --> K1["GET /api/overview<br/>GET /api/crash-trends<br/>GET /api/aadt-comparison<br/>GET /api/road-network<br/>GET /api/transport-stops"]
    K1 --> L["Browser: http://127.0.0.1:5000<br/>index.html + Chart.js"]
    
    %% Side: graphify knowledge graph
    M[["graphify /graphify .<br/>AST + semantic extraction"]] --> N["graphify-out/graph.json + graph.html"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef layer fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    class B,D,F,H,L layer
```

### Arrow Labels — Data / Payload / State Between Steps

| From → To | Payload / State Passed |
|-----------|------------------------|
| Trigger → Docker | `docker compose up -d` — starts the `road_safety_postgres` container |
| Ingestion → Bronze | Timestamped CSV + JSON per source (MMDA Tables 1–7, OSM GeoJSON, optional PSA); ingestion manifest JSON recording provenance and run status |
| Bronze → Silver | Latest Bronze files selected by embedded timestamp; SHA-256 verified; typed pandas DataFrames |
| Silver → Gold | Parquet files → `gold.fact_*` / `gold.dim_*` via SQLAlchemy `INSERT ... ON CONFLICT` (PSA) or transactional `DELETE + INSERT` (MMDA, OSM) |
| Gold → dbt | `sources.yml` points at the `gold` schema; dbt builds staging views over Gold, then mart tables over staging |
| dbt → Dashboard | `analytics.mart_*` tables queried via five read-only JSON API endpoints |
| Dashboard → Browser | JSON API responses consumed client-side by Chart.js on `index.html` |
| graphify → graphify-out | Full repository AST + semantic extraction → `graph.json`, `graph.html`, `GRAPH_REPORT.md` (sidecar; not part of the data pipeline) |

---

## 2. High-Level System Summary

The **Philippine Road Safety & Urban Mobility Data Platform** is a reproducible Bronze → Silver → Gold data platform that joins three Philippine government/open datasets (PSA crash statistics, MMDA AADT traffic counts, OpenStreetMap road network) into a PostgreSQL/PostGIS warehouse, validates them with 64 dbt tests, and exposes them through a local Flask + Chart.js dashboard.

### Lifecycle

1. **Ingestion (Bronze)** — Extractors pull raw data from the MMDA PDF, OSM PBF, and (optionally) PSA OpenSTAT API. Each run writes timestamped CSVs/JSON/GeoJSON plus a manifest recording provenance. The PSA API is currently blocked (HTTP 525), so it uses a verified fallback dataset.
2. **Silver** — Builders read **only** from Bronze (no external calls), re-verify growth arithmetic and category sums, and write typed Parquet files with a SHA-256 manifest for full traceability back to exact Bronze snapshots.
3. **Gold** — DDL creates four `gold.*` tables in PostGIS; loaders perform validated, transactional upserts/full replacements from Silver Parquet.
4. **dbt (analytics)** — Staging views (read-only over Gold) → mart tables (aggregations) → 64 tests including 5 singular business-reconciliation tests (AADT double-count guard, growth reconciliation, grain uniqueness, percentage ranges).
5. **Reporting** — A Flask backend serves five read-only JSON API endpoints backed by the marts; a Chart.js frontend renders the dashboard at `http://127.0.0.1:5000`.

A separate **graphify knowledge graph** (`graphify-out/`) indexes the code and docs for navigation, but it is not part of the data pipeline itself.

---

## 3. File-by-File Breakdown

Files are grouped by pipeline layer and listed in logical execution order. Generated/cache artifacts (`__pycache__/`, `graphify-out/`, `data/*.parquet`, `road_safety_analytics/target/`) are noted but are build outputs and are not audited line-by-line.

### 0. Pipeline Orchestration

#### `pipeline/run_pipeline.ps1`
- **Core Purpose:** PowerShell end-to-end pipeline runner. Orchestrates Bronze → Silver → Gold → dbt in order, fails fast, timestamps logs, supports `-SkipIngestion`, `-IncludeOsm`, `-SkipDbt` flags.
- **Inputs:** CLI switches; expects Docker container `road_safety_postgres` running and venv Python available.
- **Outputs:** Step logs to `logs/pipeline_<timestamp>.log`, step summary to `logs/pipeline_steps.txt`; exits non-zero on any step failure.
- **Dependencies:** `docker`, `venv\Scripts\python.exe`, `venv\Scripts\dbt.exe`; calls `ingestion/run_ingestion.py`, `processing/silver/run_silver.py`, `warehouse/ddl/apply_gold_ddl.py`, three `warehouse/loading/*.py`, `dbt build`.

---

### Layer 1 — Ingestion (Bronze)

#### `ingestion/run_ingestion.py`
- **Core Purpose:** Manifest runner that enumerates configured sources (PSA, MMDA Tables 1–7, OSM), optionally executes their extractors + validators as subprocesses, and writes a timestamped Bronze ingestion manifest.
- **Inputs:** CLI flags (`--run`, `--include-psa`, `--include-osm`, `--source`); reads `ingestion/mmda/`, `ingestion/osm/`, `ingestion/psa/` scripts.
- **Outputs:** `data/bronze/ingestion_manifest_<timestamp>.json` with per-source run status, outputs, row counts, and blocked reasons.
- **Dependencies:** `SOURCES` list hardcodes extractor/validator paths; calls `run_script()` (subprocess) on each extractor/validator; `collect_outputs()` globs `data/bronze/**`.

#### `ingestion/mmda/extract_aadt_tables.py`
- **Core Purpose:** Reconstructs MMDA AADT Tables 4–7 from the PDF's Calibri word tokens (pdfplumber table extraction garbles overlaid text layers). Validates per-row growth math and category-sum constraints; writes nothing estimated.
- **Inputs:** `MMDA AADT Report.pdf` (hardcoded absolute path at repo root); `TABLE_CONFIGS` defines crop regions, column bounds, row order, and sum groups per table.
- **Outputs:** `data/bronze/mmda/table_<n>_aadt_<ts>.csv` + `table_<n>_metadata_<ts>.json` per table.
- **Dependencies:** `pdfplumber`; called by `save_table_<n>_bronze.py` wrappers and `run_ingestion.py`.

#### `ingestion/mmda/save_table_<n>_bronze.py` (n = 1–7)
- **Core Purpose:** Thin wrappers that call `extract_aadt_tables.extract_rows()` / `save_table_bronze()` for their table number; Tables 1–3 have their own logic (not fully read), Tables 4–7 share `extract_aadt_tables.py`.
- **Inputs:** None (reads PDF directly).
- **Outputs:** Bronze CSV + metadata JSON per table.
- **Dependencies:** `ingestion/mmda/extract_aadt_tables.py`.

#### `ingestion/mmda/validate_table_<n>.py` (n = 1–7)
- **Core Purpose:** Validators that re-check Bronze CSV integrity (growth math, row order, sum constraints) after extraction.
- **Inputs:** The Bronze CSV just written.
- **Outputs:** Pass/fail (exit code).
- **Dependencies:** Called by `run_ingestion.py`.

#### `ingestion/osm/run_osm_ingestion.py`
- **Core Purpose:** OSM entry point: downloads Geofabrik Philippines PBF (only if no local snapshot or `--force-download`), then extracts Metro Manila roads + stops via `extract_metro_manila.extract()`.
- **Inputs:** CLI flags (`--pbf`, `--force-download`, `--url`, `--index`, `--force-extract`); `osm_common.PBF_URL`.
- **Outputs:** `data/bronze/openstreetmap/philippines/...philippines-latest.osm.pbf` and `metro_manila/retrieved_at=*/{roads,transport_stops}.geojson + feature_summary.csv + metadata_*.json`.
- **Dependencies:** `download_philippines_pbf.py`, `extract_metro_manila.py`, `osm_common.py`; large ~590 MB download.

#### `ingestion/osm/download_philippines_pbf.py` / `extract_metro_manila.py` / `osm_common.py` / `validate_osm.py`
- **Core Purpose:** PBF download, OSM extraction (pyosmium flex_mem index), and validation of the Metro Manila extract.
- **Inputs:** PBF URL/path.
- **Outputs:** GeoJSON + feature summary + validation pass/fail.
- **Dependencies:** `pyosmium`, `ijson`; `run_osm_ingestion.py`.

#### `ingestion/psa/Extract_psa.py`
- **Core Purpose:** PSA OpenSTAT extractor (Table 17.9). Disabled by default — API returns HTTP 525 (Cloudflare); only runs with `--include-psa`.
- **Inputs:** PSA OpenSTAT API endpoint.
- **Outputs:** `data/bronze/psa/psa_road_crashes_<ts>.csv` + `psa_metadata_<ts>.json`.
- **Dependencies:** `run_ingestion.py` gates it behind `--include-psa`.

---

### Layer 2 — Processing (Silver)

#### `processing/silver/common.py`
- **Core Purpose:** Shared Silver helpers: SHA-256 file hashing, AADT/percentage parsers (handle thousands separators and parenthesized negatives), Bronze CSV reader, latest-Bronze selector by timestamp, Parquet writer, provenance lister.
- **Inputs:** Bronze files under `data/bronze/`.
- **Outputs:** Utility functions used by all three Silver builders; no direct file output.
- **Dependencies:** Imported by `run_silver.py`, `build_silver_psa.py`, `build_silver_mmda.py`, `build_silver_osm.py`.

#### `processing/silver/run_silver.py`
- **Core Purpose:** Orchestrates all three Silver builders and writes `data/silver/silver_manifest.json` with SHA-256 digests linking every Silver file back to its Bronze snapshot.
- **Inputs:** Bronze CSVs/GeoJSON/Parquet.
- **Outputs:** `data/silver/psa/psa_road_crashes.parquet`, `data/silver/mmda/mmda_aadt_observations.parquet`, `data/silver/openstreetmap/{roads,transport_stops}.parquet`, plus manifest.
- **Dependencies:** `common.py`, `build_silver_psa.py`, `build_silver_mmda.py`, `build_silver_osm.py`.

#### `processing/silver/build_silver_psa.py`
- **Core Purpose:** Converts wide PSA API CSV (years as columns) to tidy long Parquet: one row per year 2018–2024. Asserts against known verified values (2023: 85,954; 2024: 88,101).
- **Inputs:** Latest `data/bronze/psa/psa_road_crashes_*.csv` + metadata.
- **Outputs:** `data/silver/psa/psa_road_crashes.parquet` (7 rows).
- **Dependencies:** `common.py`.

#### `processing/silver/build_silver_mmda.py`
- **Core Purpose:** Unifies MMDA Tables 1–7 into one typed observation Parquet. Re-verifies growth arithmetic (`aadt_2023 - aadt_baseline == growth_volume`) and category-sum guards (details sum to section/grand totals; never sum details with totals).
- **Inputs:** Latest Bronze CSVs for Tables 1–7.
- **Outputs:** `data/silver/mmda/mmda_aadt_observations.parquet` (79 rows).
- **Dependencies:** `common.py`.

#### `processing/silver/build_silver_osm.py`
- **Core Purpose:** Streams Bronze GeoJSON with `ijson` (no full-document memory load), flattens OSM tags into typed columns, converts geometry to WKT, validates row counts against Bronze metadata, asserts uniqueness of `osm_id`.
- **Inputs:** Latest `data/bronze/openstreetmap/metro_manila/retrieved_at=*/{roads,transport_stops}.geojson`.
- **Outputs:** `data/silver/openstreetmap/roads.parquet` (218,966 rows) + `transport_stops.parquet` (5,139 rows).
- **Dependencies:** `ijson`, `pandas`, `pyarrow`; `common.py`.

---

### Layer 3 — Warehouse (Gold)

#### `warehouse/ddl/apply_gold_ddl.py`
- **Core Purpose:** Reads all `*.sql` in the DDL directory in filename order, executes inside one SQLAlchemy transaction, then verifies the four `gold.*` tables exist with expected geometry type/SRID via `geometry_columns`.
- **Inputs:** SQL DDL files in `warehouse/ddl/`; `.env` credentials.
- **Outputs:** `gold.fact_crash_statistics`, `gold.fact_aadt_observations`, `gold.dim_road_segment`, `gold.dim_transport_stop` schema.
- **Dependencies:** `python-dotenv`, `sqlalchemy` (psycopg2); `warehouse/ddl/001_create_gold_schema.sql`.

#### `warehouse/ddl/001_create_gold_schema.sql`
- **Core Purpose:** DDL creating the `gold` schema and four tables with PKs, constraints, and PostGIS geometry columns.
- **Inputs:** None.
- **Outputs:** Gold schema objects in PostgreSQL.
- **Dependencies:** Executed by `apply_gold_ddl.py`.

#### `warehouse/loading/load_psa_crash_statistics.py`
- **Core Purpose:** ETL loader: reads Silver PSA Parquet, validates (required columns, no NULLs, no duplicates, year range, non-negative counts), transforms to records, upserts into `gold.fact_crash_statistics` via `ON CONFLICT`, verifies row count.
- **Inputs:** `data/silver/psa/psa_road_crashes.parquet`; `.env`.
- **Outputs:** 7 rows upserted into `gold.fact_crash_statistics`.
- **Dependencies:** `pandas`, `sqlalchemy`, `python-dotenv`.

#### `warehouse/loading/load_mmda_aadt_observations.py`
- **Core Purpose:** ETL loader: reads Silver MMDA Parquet, validates (columns, table range 1–7, baseline/comparison non-null, AADT non-negative, growth math recompute), full-replaces `gold.fact_aadt_observations` in a transaction (`DELETE` + `INSERT`), asserts exactly 79 records.
- **Inputs:** `data/silver/mmda/mmda_aadt_observations.parquet`; `.env`.
- **Outputs:** 79 rows loaded into `gold.fact_aadt_observations`.
- **Dependencies:** `pandas`, `sqlalchemy`, `python-dotenv`.

#### `warehouse/loading/load_osm_dimensions.py`
- **Core Purpose:** ETL loader: reads Silver roads + stops Parquet, validates (columns, no null osm_id/geometry, uniqueness, WKT prefixes), batched INSERT (5000 rows/batch) using `ST_GeomFromText(..., 4326)`, single transaction rollback on failure, verifies counts and geometry types/SRID.
- **Inputs:** `data/silver/openstreetmap/{roads,transport_stops}.parquet`; `.env`.
- **Outputs:** 218,966 road segments + 5,139 transport stops into `gold.dim_*` tables.
- **Dependencies:** `pandas`, `sqlalchemy`, `python-dotenv`; PostGIS.

---

### Layer 4 — dbt (analytics)

#### `road_safety_analytics/dbt_project.yml`
- **Core Purpose:** dbt project config: profile `road_safety_analytics`, model paths, staging materialized as views, marts as tables.
- **Inputs:** `~/.dbt/profiles.yml` (outside repo, postgres target).
- **Outputs:** dbt build artifacts in `target/`.
- **Dependencies:** `dbt-core[postgres]`.

#### `road_safety_analytics/models/sources.yml`
- **Core Purpose:** dbt source definition: `gold` schema exposing the four Gold tables to dbt models.
- **Inputs:** Gold tables loaded by warehouse loaders.
- **Outputs:** Source metadata for staging models.
- **Dependencies:** Gold schema must exist first.

#### `road_safety_analytics/models/staging/schema.yml`
- **Core Purpose:** Column-level data tests on staging models: `unique`/`not_null` on IDs, `accepted_values` on year (2018–2024) and record types.
- **Inputs:** Staging SQL models.
- **Outputs:** dbt test definitions.
- **Dependencies:** Staging `.sql` models.

#### `road_safety_analytics/models/staging/stg_*.sql` (4 files)
- **Core Purpose:** Read-only staging views over Gold sources: `stg_psa__crash_statistics`, `stg_mmda__aadt_observations`, `stg_osm__road_segments`, `stg_osm__transport_stops`. All materialized as views.
- **Inputs:** `{{ source('gold', '...') }}`.
- **Outputs:** `analytics.stg_*` views consumed by marts.
- **Dependencies:** `sources.yml`.

#### `road_safety_analytics/models/marts/schema.yml`
- **Core Purpose:** Column-level tests on the four mart models (accepted values, not_null, unique).
- **Inputs:** Mart SQL models.
- **Outputs:** dbt test definitions.
- **Dependencies:** Mart `.sql` models.

#### `road_safety_analytics/models/marts/*.sql` (4 files)
- **Core Purpose:** Aggregation marts: `mart_annual_crash_trends` (YoY via LAG), `mart_aadt_traffic_comparison` (additive_safe / is_citywide_total classification), `mart_road_network_summary` (by highway + oneway), `mart_transport_stop_summary` (by stop_kind + public_transport_class).
- **Inputs:** `{{ ref('stg_*') }}` staging views.
- **Outputs:** `analytics.mart_*` tables consumed by dashboard API.
- **Dependencies:** Staging views.

#### `road_safety_analytics/tests/singular/*.sql` (5 files)
- **Core Purpose:** Singular business-reconciliation tests: AADT double-count guard, growth reconciliation, OSM staging reconciliation, mart grain uniqueness, percentage ranges.
- **Inputs:** Mart/staging tables.
- **Outputs:** Pass/fail when `dbt build` runs.
- **Dependencies:** `dbt build`.

---

### Layer 5 — Reporting (Dashboard)

#### `reporting/dashboard/__main__.py`
- **Core Purpose:** Flask app entry point: `python -m dashboard` runs on `127.0.0.1:5000`, debug off.
- **Inputs:** None.
- **Outputs:** HTTP server.
- **Dependencies:** `reporting/dashboard/app.py`.

#### `reporting/dashboard/app.py`
- **Core Purpose:** Flask application factory: registers `api_bp`, serves `index.html` and favicon.
- **Inputs:** `Settings` from env.
- **Outputs:** Flask app object.
- **Dependencies:** `config.py`, `api/__init__.py`, `templates/index.html`.

#### `reporting/dashboard/config.py`
- **Core Purpose:** `Settings` dataclass reading `.env` (git-ignored) for Postgres credentials; builds `conninfo` dict with 5s connect timeout and 10s statement timeout.
- **Inputs:** Repository-root `.env`.
- **Outputs:** `Settings` object consumed by `db.py` and `routes.py`.
- **Dependencies:** `python-dotenv`.

#### `reporting/dashboard/db.py`
- **Core Purpose:** Read-only PostgreSQL access layer: `psycopg` connections with `dict_row`, `DatabaseUnavailable` exception, JSON-safe value conversion (Decimal, date/datetime, dict/list).
- **Inputs:** `Settings.conninfo`; SQL strings + params.
- **Outputs:** List of JSON-safe row dicts.
- **Dependencies:** `psycopg 3`, `config.py`.

#### `reporting/dashboard/api/routes.py`
- **Core Purpose:** Five read-only JSON endpoints: `/overview` (KPIs), `/crash-trends`, `/aadt-comparison` (with citywide + tables), `/road-network` (with surface distribution from Gold), `/transport-stops`. All SQL mirrors `dashboard_queries.sql`. Never modifies Gold.
- **Inputs:** `Settings` from Flask config; query parameters (none currently).
- **Outputs:** JSON responses with `meta.limitations` documenting known data limitations.
- **Dependencies:** `db.py`; PostgreSQL `analytics.mart_*` + `gold.dim_road_segment`.

#### `reporting/dashboard/templates/index.html`
- **Core Purpose:** Dashboard frontend shell; Chart.js charts consume the API endpoints.
- **Inputs:** API JSON responses (fetched client-side).
- **Outputs:** Rendered HTML in browser.
- **Dependencies:** `static/js/dashboard.js`, `static/js/charts.js`, `static/css/style.css`, `static/vendor/chart.umd.min.js`.

#### `reporting/dashboard/static/js/dashboard.js` / `charts.js` / `style.css`
- **Core Purpose:** Frontend interactivity and chart rendering (not fully read; referenced by index.html).
- **Inputs:** API data.
- **Outputs:** Browser UI.
- **Dependencies:** Chart.js UMD.

#### `reporting/dashboard_queries.sql`
- **Core Purpose:** Reference SQL for the five dashboard queries (duplicated as string constants in `routes.py`).
- **Inputs:** None (documentation/reference).
- **Outputs:** SQL text.
- **Dependencies:** `analytics.mart_*` tables.

---

### Configuration, Docs & Generated Artifacts

| File / Path | Purpose |
|-------------|---------|
| `README.md` | Project docs: architecture diagram, datasets, setup, pipeline commands, data dictionary, known limitations |
| `requirements.txt` | Python deps for ingestion/silver (pandas, pdfplumber, pyarrow, etc.) |
| `reporting/dashboard/requirements.txt` | Flask, psycopg, python-dotenv, Chart.js (vendor) |
| `docker-compose.yml` | PostGIS PostgreSQL container definition |
| `.env` | (git-ignored) Postgres credentials — never committed |
| `docs/` | Status docs, validation record, recovery guide, Graphify records, portfolio screenshots |
| `graphify-out/` | Generated knowledge graph (graph.json, graph.html, GRAPH_REPORT.md) — not part of the data pipeline |
| `road_safety_analytics/target/` | dbt build outputs (manifest, catalog, compiled SQL, run results) — generated |
| `data/bronze/`, `data/silver/` | Data layers — Bronze raw + Silver Parquet (generated per run) |
| `logs/` | Pipeline run logs |

---

## 4. Areas for Improvement (Architect's Review)

### Critical / High Priority

#### 1. Hardcoded absolute paths break portability
`ingestion/mmda/extract_aadt_tables.py` line 20 uses `PDF_PATH = Path(r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf")` — an absolute Windows path. This will not run on any other machine or CI. **Fix:** make it relative to `PROJECT_ROOT` or configurable via env/CLI, and commit the PDF to the repo (or document where to place it).

#### 2. Secret management is informal
`.env` is git-ignored (good), but there is no example `.env.template` committed, so onboarding requires tribal knowledge. `~/.dbt/profiles.yml` is also outside the repo. **Fix:** add a `.env.example` and a `profiles.yml` template with placeholder values.

#### 3. Pipeline has no idempotency guard on re-runs of ingestion
`run_ingestion.py` always writes a new timestamped manifest and re-extracts MMDA tables even when nothing changed. This is safe (deterministic against the PDF) but wasteful. **Fix:** consider a content-hash skip or "only if source changed" check.

#### 4. dbt tests are not wired into CI automatically
`run_pipeline.ps1` runs `dbt build`, but there's no mention of a GitHub Actions workflow that runs `dbt build` on PR/merge (despite `.github/workflows/` being listed in the repo layout). **Fix:** add a CI workflow that runs `dbt build` on PRs to prevent broken models from merging.

---

### Medium Priority

#### 5. Duplicated SQL between `routes.py` and `dashboard_queries.sql`
`reporting/dashboard/api/routes.py` embeds the same SQL as string constants that also exist in `reporting/dashboard_queries.sql`. Single source of truth is violated. **Fix:** load the SQL from the `.sql` file at runtime, or generate one from the other.

#### 6. No connection pooling / engine reuse in warehouse loaders
Each `load_*.py` creates its own SQLAlchemy engine and disposes it. For the OSM loader (218,966 rows in 5000-row batches ≈ 44 batches), this is acceptable, but a shared engine/session factory would be cleaner and easier to test.

#### 7. PSA Silver has hardcoded "known verified" values
`build_silver_psa.py` `KNOWN_VERIFIED = {2023: 85954, 2024: 88101}` is a runtime assertion baked into code. If the source is ever re-published with corrections, the pipeline breaks. **Fix:** move these to a validation config file or make them optional warnings rather than hard failures.

#### 8. No schema evolution / migration story for Gold
DDL is idempotent `CREATE TABLE` but there's no `ALTER TABLE` migration path. Changing a column requires manual DDL edits. **Fix:** add a migration tool or at least document the break/fix process for schema changes.

#### 9. Dashboard has no authentication / is bound to localhost only
`app.run(host="127.0.0.1")` limits exposure (good for local use), but there's no auth layer. If deployed beyond localhost, it exposes KPI data without access control. **Fix:** document that this is local-only by design, or add basic auth if exposed.

---

### Low Priority / Polish

#### 10. `graphify-out/` is inside the git tree
The generated knowledge graph will appear in `git status`. **Fix:** add `graphify-out/` to `.gitignore` (or commit only the report if the team wants to share it).

#### 11. `__pycache__` and `*.pyc` present
The repository listing shows `__pycache__` directories. **Fix:** confirm `.gitignore` covers them; they should never be committed.

#### 12. Error handling in `run_pipeline.ps1` is PowerShell-specific
The pipeline runner is Windows PowerShell only. **Fix:** if cross-platform runners are needed, consider a Makefile, `justfile`, or a Python orchestrator.

#### 13. No unit tests for Python ETL code
dbt covers data tests, but there are no pytest unit tests for `parse_aadt_value`, `parse_percentage`, `check_growth_math`, or the Silver builders. **Fix:** add a `tests/` directory at repo root with unit tests for the pure functions in `common.py` and the builders.

---

### Bottom Line

The platform is **well-architected** — clean Bronze→Silver→Gold separation, full provenance/SHA-256 traceability, transactional Gold loads, read-only dashboard, 64 dbt tests — and production-sound for a portfolio/demo project. The main work before it's truly "audit-ready and portable" is: removing hardcoded paths, adding `.env`/`dbt` templates, wiring dbt into CI, deduplicating SQL, and adding unit tests for the Python ETL layer.
