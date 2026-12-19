# Warehouse & Gold Loading Status

## 1. Objective

Load the validated Silver Parquet datasets into the PostgreSQL/PostGIS Gold
layer, with a reproducible schema, transactional writes and post-load
verification. Loaders read only `data/silver/`; they never call the PSA API,
download the OSM PBF or re-extract the MMDA PDF.

## 2. Components

| Path | Purpose |
|---|---|
| `docker-compose.yml` | PostgreSQL 16 + PostGIS 3.5 (`road_safety_postgres`, port 5432, healthcheck, named volume). Credentials come from `.env`. |
| `warehouse/ddl/001_create_gold_schema.sql` | Idempotent DDL: enables PostGIS, creates the `gold` schema, four tables, identity keys, constraints and indexes. Mirrors the live schema. |
| `warehouse/ddl/apply_gold_ddl.py` | Applies every `*.sql` file in one transaction, then verifies the four tables, geometry column SRIDs and the geometry type/SRID of every populated row. |
| `warehouse/loading/inspect_osm_silver.py` | Pre-load QA of OSM WKT geometry: types, invalid/empty/null, parsing errors, coordinate bounds. |
| `warehouse/loading/load_psa_crash_statistics.py` | Silver PSA → `gold.fact_crash_statistics` (7 rows). |
| `warehouse/loading/load_mmda_aadt_observations.py` | Silver MMDA → `gold.fact_aadt_observations` (79 rows). |
| `warehouse/loading/load_osm_dimensions.py` | Silver OSM → `gold.dim_road_segment` (218,966 rows) and `gold.dim_transport_stop` (5,139 rows). |

## 3. Gold schema

Every table has a `GENERATED ALWAYS AS IDENTITY` bigint surrogate primary key
plus a `loaded_at timestamptz DEFAULT CURRENT_TIMESTAMP` audit column.

| Table | Key | Columns (types) | Constraints / indexes |
|---|---|---|---|
| `gold.fact_crash_statistics` | `crash_statistic_id` | `year smallint NOT NULL`, `characteristic_code varchar(50) NOT NULL`, `characteristic_label text NOT NULL`, `crash_count bigint NOT NULL`, `source_dataset text`, `source_file text` | `UNIQUE (year, characteristic_code)` — the upsert target; `CHECK (crash_count >= 0)`; index on `year` |
| `gold.fact_aadt_observations` | `aadt_observation_id` | `source_table smallint NOT NULL`, `table_description text NOT NULL`, `source_row text`, `record_type varchar(50)`, `section text`, `category text`, `is_total boolean DEFAULT false`, `road_class text`, `thoroughfare text`, `vehicle_type text`, `vehicle_purpose text`, `baseline_year smallint NOT NULL`, `comparison_year smallint NOT NULL`, `aadt_baseline bigint`, `aadt_comparison bigint`, `growth_volume bigint`, `growth_percentage numeric(14,6)`, `source_file text` | `CHECK (aadt_baseline >= 0)`, `CHECK (aadt_comparison >= 0)`; indexes on `source_table`, `thoroughfare`, `vehicle_type` |
| `gold.dim_road_segment` | `road_segment_id` | `osm_id bigint NOT NULL`, `highway varchar(100)`, `name text`, `ref text`, `lanes numeric(5,2)`, `oneway text`, `surface text`, `maxspeed text`, `geom geometry(Geometry, 4326)` | `UNIQUE (osm_id)`; GiST index on `geom`; B-tree index on `highway` |
| `gold.dim_transport_stop` | `transport_stop_id` | `osm_id bigint NOT NULL`, `stop_kind varchar(100)`, `public_transport varchar(100)`, `name text`, `geom geometry(Geometry, 4326)` | `UNIQUE (osm_id)`; GiST index on `geom`; B-tree index on `stop_kind` |

Notes on the schema:

- Geometry columns are generic `geometry(Geometry, 4326)` (the live schema),
  not typmod-constrained. Correctness is enforced at load/verify time: all
  218,966 road rows are `LINESTRING` and all 5,139 stop rows are `POINT`,
  both SRID 4326.
- `fact_aadt_observations` dimension columns are nullable because each MMDA
  table populates a different subset. `is_total` defaults to `false`.
- The DDL includes `CREATE EXTENSION IF NOT EXISTS postgis;` because a
  freshly created database does not inherit the extension from the template.

Schema facts checked against the Silver files on 2026-12-19: every MMDA row
satisfies `aadt_2023 - aadt_baseline = growth_volume`; `lanes` is an
integer-valued float with 165,805 nulls; `osm_id` is unique in both OSM
datasets; 136,164 road names, 211,783 `ref`s and 209 stop names are null.

## 4. How to run

From the repository root, with `.env` populated and Docker Desktop running
(unpause/restart it if the daemon is paused — `docker desktop status`):

```powershell
# 1. Start PostgreSQL + PostGIS
docker compose up -d

# 2. Create the gold schema and tables (idempotent)
.\venv\Scripts\python.exe warehouse\ddl\apply_gold_ddl.py

# 3. Optional pre-load geometry QA
.\venv\Scripts\python.exe warehouse\loading\inspect_osm_silver.py

# 4. Load the three Silver datasets (order is not significant)
.\venv\Scripts\python.exe warehouse\loading\load_psa_crash_statistics.py
.\venv\Scripts\python.exe warehouse\loading\load_mmda_aadt_observations.py
.\venv\Scripts\python.exe warehouse\loading\load_osm_dimensions.py
```

Alternative DDL application with `psql` if installed:

```powershell
psql -h localhost -p 5432 -U $env:POSTGRES_USER -d $env:POSTGRES_DB `
     -f warehouse\ddl\001_create_gold_schema.sql
```

`apply_gold_ddl.py` and all three loaders read `POSTGRES_HOST` (default
`localhost`) and `POSTGRES_PORT` (default `5432`) from the environment, and
resolve Silver paths from the project root, so they can be run from any
working directory and pointed at another database via `POSTGRES_DB`.

### Loader behaviour

- **PSA** — validates required columns, no nulls, no duplicate
  `(year, characteristic_code)`, non-negative counts, plausible years; loads
  with `INSERT ... ON CONFLICT (year, characteristic_code) DO UPDATE` so
  reruns refresh `loaded_at`; then prints the Gold rows.
- **MMDA** — validates 17 required columns, non-negative AADT, recomputes
  `aadt_2023 - aadt_baseline` growth; maps `aadt_2023` to `aadt_comparison`
  with `comparison_year = 2023`; performs a **full transactional replace**
  (`DELETE` + `INSERT` in one `engine.begin()`) and asserts exactly **79**
  rows afterwards.
- **OSM** — validates required columns, non-null and unique `osm_id`,
  non-null WKT; converts pandas NaN to SQL `NULL` for text columns and to a
  nullable integer for `lanes`; inserts in 5,000-row batches with
  `ST_GeomFromText(..., 4326)` inside one transaction that replaces both
  dimension tables; verifies row counts match Silver and every geometry
  reports SRID 4326 with the expected type.

## 5. Execution record (2026-12-19)

Docker Desktop was paused at the start of the session; it was restarted with
`docker desktop restart` and `road_safety_postgres` came up healthy.

**Bug found and fixed.** The previous OSM load had written pandas NaN into
PostgreSQL as the literal string `'NaN'` (136,164 road names, 211,783 refs,
182,209 oneway, 154,856 surface, 196,859 maxspeed, 209 stop names) and as
numeric `NaN` in `lanes` (165,805 rows). `load_osm_dimensions.py` now maps
NaN to SQL `NULL` and `lanes` to a nullable integer; the Silver paths and
`.env` were also anchored to the project root.

**Reproducibility proof.** A scratch database (`road_safety_ddl_test`,
template1, no PostGIS) was created, the DDL applied, and the resulting schema
compared to `road_safety_dw`:

```
columns: IDENTICAL (46 entries)
constraints: IDENTICAL (10 entries)
indexes: IDENTICAL (15 entries)
```

All three loaders were then run against the fresh scratch database and
completed:

```
PSA LOADING PIPELINE COMPLETED      7 rows
MMDA LOADING PIPELINE COMPLETED     79 rows
OSM LOADING PIPELINE COMPLETED      218,966 roads / 5,139 stops
PostGIS geometry verification:
('dim_road_segment', 4326, 'LINESTRING', 218966)
('dim_transport_stop', 4326, 'POINT', 5139)
```

The scratch database was dropped afterwards.

**Live database (`road_safety_dw`) re-verified after reload:**

```
apply_gold_ddl.py                    PASSED (idempotent on existing schema)
fact_crash_statistics                7     years 2018..2024
fact_aadt_observations               79    growth-math violations: 0
dim_road_segment                     218,966  lanes NaN: 0, literal 'NaN' text: 0
dim_transport_stop                   5,139    literal 'NaN' text: 0
```

## 6. Guardrails honoured

- No PSA API requests, PBF downloads or PDF re-extractions.
- No values are estimated; Gold rows are Silver rows plus typed casts and
  provenance/audit columns (`loaded_at`).
- MMDA and OSM replacements run in a single transaction; a failed load
  leaves the previous Gold state intact.
- Dataset meaning is unchanged: PSA is aggregated crash counts, MMDA is
  historical AADT comparison, OSM is mapped geometry only. Gold tables are
  not directly joinable without documented geography/period/classification
  alignment.

## 7. Next stage

dbt staging/analytical models over the Gold tables, Airflow orchestration of
the Bronze → Silver → Gold chain, and Power BI dashboards, as listed in
`Final Architecture.md`.
