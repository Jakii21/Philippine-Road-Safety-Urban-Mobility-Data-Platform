# Philippine Road Safety & Urban Mobility Data Platform

A reproducible end-to-end data platform that ingests Philippine road
crash statistics and urban-mobility datasets, processes them through a
Bronze → Silver → Gold data-warehouse architecture, and exposes
analyst-ready marts and tests via dbt.

## Business problem

Road-safety planning in Metro Manila needs to see crash trends
alongside the traffic and road-network context that produces them:
which thoroughfares are growing in traffic, how the road network is
composed, and where public transport is served. This project joins
that evidence in one warehouse: PSA annual crash statistics, MMDA
AADT traffic observations, and OpenStreetMap road/transport data —
with data-quality tests proving the numbers reconcile end to end.

## Datasets

| Dataset | Source | Period | Coverage |
|---|---|---|---|
| Road crash statistics | PSA OpenSTAT (Table 17.9, MMARAS origin) | 2018–2024 | Metro Manila |
| AADT observations | MMDA AADT report (CPBRD Congress report PDF) | 2013/2017 → 2023 comparisons | Metro Manila roads, 7 source tables |
| Road segments | OpenStreetMap (Geofabrik Philippines extract) | extract at ingestion | Metro Manila study bbox, 218,966 segments |
| Transport stops | OpenStreetMap (same extract) | extract at ingestion | Metro Manila study bbox, 5,139 stops |

## Architecture

```
                    ┌──────────────┐
   PSA OpenSTAT ───►│              │
   MMDA AADT PDF ──►│  Bronze      │  raw extracts + manifests
   OSM PBF/GeoJSON─►│  (data/)     │  provenance, no cleaning
                    └──────┬───────┘
                           ▼
                    ┌──────────────┐
                    │  Silver      │  cleaned, typed parquet +
                    │ (data/)      │  SHA-256 manifest
                    └──────┬───────┘
                           ▼
                    ┌──────────────┐
                    │  Gold        │  PostgreSQL + PostGIS
                    │ (gold.*)     │  validated facts & dims
                    └──────┬───────┘
                           ▼
   ┌─────────────────────────────────────────────────┐
   │ dbt (road_safety_analytics)                     │
   │                                                 │
   │  staging views (analytics.stg_*)                │
   │      ├── 21 structural tests                    │
   │      ▼                                           │
   │  marts (analytics.mart_*)  4 tables              │
   │      ├── AADT traffic comparison                 │
   │      ├── road network summary                    │
   │      ├── transport stop summary                  │
   │      └── annual crash trends                     │
   │      + 64 tests total incl. singular business    │
   │        reconciliation tests                      │
   └─────────────────────┬───────────────────────────┘
                         ▼
              reporting/dashboard_queries.sql
                         │
                         ▼
        Flask + Chart.js web dashboard
       (http://127.0.0.1:5000, local only)
```

## Technology

| Technology | Role |
|---|---|
| Python 3 + pandas | Bronze ingestion, Silver processing |
| Docker (PostGIS image) | PostgreSQL 16 + PostGIS database |
| dbt Core | Staging, marts, data tests, documentation, lineage |
| Flask + psycopg 3 + Chart.js | Interactive local reporting dashboard (`reporting/dashboard/`) |
| Git + GitHub Actions | Version control and CI validation |

## Repository layout

```
├── ingestion/          # Bronze extractors + run_ingestion.py manifest runner
├── data/bronze/        # raw extracts and ingestion manifests
├── processing/silver/  # Silver builders + run_silver.py + validators
├── data/silver/        # cleaned parquet + silver manifest (SHA-256)
├── warehouse/          # Gold DDL + loaders (load_*.py)
├── road_safety_analytics/  # dbt project (sources, staging, marts, tests)
├── pipeline/           # run_pipeline.ps1 end-to-end runner
├── reporting/          # dashboard_queries.sql + Flask/Chart.js dashboard
├── docs/screenshots/   # validated portfolio evidence (dbt, graphify, dashboard)
├── .github/workflows/  # dbt validation CI
├── docs/               # status docs, validation record, recovery guide
└── requirements.txt
```

## Setup

Prerequisites: Docker Desktop, a PostgreSQL-compatible Postgres image,
Python 3.10+ with a venv.

```powershell
# 1. Database (PostGIS-enabled PostgreSQL)
docker compose up -d

# 2. Credentials — create .env at the repository root (never commit it)
#    POSTGRES_DB=road_safety_dw
#    POSTGRES_USER=road_safety_user
#    POSTGRES_PASSWORD=<your password>

# 3. Python environment
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 4. dbt
pip install 'dbt-core[postgres]'
# dbt uses ~/.dbt/profiles.yml (postgres target → schema analytics);
# the profile must point at the .env credentials.

# 5. Reporting dashboard (Flask + psycopg 3 + Chart.js)
pip install -r reporting/dashboard/requirements.txt
```

## Running the pipeline

```powershell
# Full end-to-end run (ingestion → silver → gold → dbt), with logging
powershell -File pipeline/run_pipeline.ps1

# Rebuild warehouse + marts from existing Bronze snapshots
powershell -File pipeline/run_pipeline.ps1 -SkipIngestion

# Individual stages
.\venv\Scripts\python.exe ingestion\run_ingestion.py            # Bronze manifest
.\venv\Scripts\python.exe processing\silver\run_silver.py      # Silver
.\venv\Scripts\python.exe warehouse\ddl\apply_gold_ddl.py      # Gold DDL
.\venv\Scripts\python.exe warehouse\loading\load_psa_crash_statistics.py
.\venv\Scripts\python.exe warehouse\loading\load_mmda_aadt_observations.py
.\venv\Scripts\python.exe warehouse\loading\load_osm_dimensions.py
cd road_safety_analytics
dbt build              # models + all tests
dbt docs generate      # documentation + lineage
dbt docs serve         # http://localhost:8080
```

### Reporting dashboard (Phase F)

```powershell
cd reporting
..\venv\Scripts\python.exe -m dashboard
# open http://127.0.0.1:5000
```

The dashboard consumes the four existing analytics marts through five read-only
JSON endpoints (`/api/overview`, `/api/crash-trends`, `/api/aadt-comparison`,
`/api/road-network`, `/api/transport-stops`) and never exposes `.env`
credentials to the browser. Full setup, API contract and validation results:
`docs/DASHBOARD_DOCUMENTATION.md`. Screenshots: `docs/PORTFOLIO_SCREENSHOTS.md`.

Recovery from a failed step: `docs/PIPELINE_RECOVERY.md`.
Validation record: `docs/END_TO_END_VALIDATION.md`.

## Gold tables and marts (data dictionary)

### gold.fact_crash_statistics (7 rows)
One row per (year, characteristic). PSA Table 17.9 aggregated crash
incidents, Metro Manila 2018–2024. Key `crash_statistic_id`; natural
key `(year, characteristic_code)`; `crash_count` = annual incident
count.

### gold.fact_aadt_observations (79 rows)
One row per MMDA source table row. Carries `record_type`
(`detail` / `section_total` / `subtotal` / `grand_total`) and
`is_total`; `aadt_baseline` / `aadt_comparison` (veh/day);
`growth_volume` and `growth_percentage` (negatives are legitimate
declines). Baseline is 2013 for six tables and 2017 for Table 4.

### gold.dim_road_segment (218,966 rows)
OSM highway=* ways in the Metro Manila study bbox. `osm_id` is the
natural key; attributes: `highway`, `name`, `ref`, `lanes`, `oneway`,
`surface`, `maxspeed`; `geom` = LineString (EPSG:4326).

### gold.dim_transport_stop (5,139 rows)
OSM public-transport stop nodes. `osm_id` natural key; `stop_kind`,
`public_transport`, `name`; `geom` = Point (EPSG:4326).

### analytics marts (dbt)
| Mart | Grain | Purpose |
|---|---|---|
| `mart_annual_crash_trends` | (year, characteristic) | YoY crash counts and % change |
| `mart_aadt_traffic_comparison` | (source_table, source_row) | AADT growth with double-count-safe classification (`additive_safe`, `is_citywide_total`) |
| `mart_road_network_summary` | (highway, oneway_class) | Network composition, lane stats, attribute coverage |
| `mart_transport_stop_summary` | (stop_kind, public_transport_class) | Stop-type mix and coverage |

MMDA additivity rule: detail rows roll up into their
section/subtotal/grand-total rows — **never sum details with their
totals**. Citywide totals come from `grand_total` rows only.

## Data quality

- 64 dbt tests pass (structural + 5 singular business tests: AADT
  double-count guard, growth reconciliation, OSM staging
  reconciliation, mart grain uniqueness, percentage ranges).
- Gold counts reconcile with QA baselines: 7 / 79 / 218,966 / 5,139.
- Reruns are idempotent (transactional replace / upsert loaders, dbt
  views + tables).

## Known limitations

- PSA OpenSTAT API returns HTTP 525 (Cloudflare); the PSA Bronze layer
  uses the available fallback dataset and records this in the
  ingestion manifest. No values were invented.
- MMDA percentages are published at one decimal place; growth is
  measured against the 2013 (or 2017, Table 4) baselines only.
- OSM attribute coverage is partial by nature of the source; summaries
  report coverage percentages rather than assuming completeness.
- Crash data has no location geometry; crash and traffic analyses are
  thematic, not spatial, in this dataset.

## Secrets

Credentials live in the repository-root `.env` (git-ignored) and in
`~/.dbt/profiles.yml` (outside the repository). Nothing secret is
committed; `.gitignore` covers `.env`, dbt `target/`/`logs/`, and
Python bytecode.

