
# Silver Processing Status

## 1. Objective

Move the validated Bronze snapshots into the Silver layer as clean, typed,
queryable Parquet datasets, with provenance, without calling the PSA API or
re-downloading any source file.

## 2. Datasets

| Dataset | File | Rows | Source |
|---|---|---|---|
| PSA road crash incidents (2018–2024) | `data/silver/psa/psa_road_crashes.parquet` | 7 | Bronze PSA CSV (wide → tidy long) |
| MMDA AADT observations, Tables 1–7 | `data/silver/mmda/mmda_aadt_observations.parquet` | 79 | Latest Bronze MMDA CSVs per table |
| OSM Metro Manila roads | `data/silver/openstreetmap/roads.parquet` | 218,966 | Bronze `roads.geojson` (streamed via ijson) |
| OSM transport stops | `data/silver/openstreetmap/transport_stops.parquet` | 5,139 | Bronze `transport_stops.geojson` |
| Silver manifest | `data/silver/silver_manifest.json` | — | Inputs (SHA-256) and output stats |

## 3. Normalization rules

- **PSA:** one row per year; typed `int` `crash_count`; provenance columns
  (`source_file`, `api_url`, `extracted_at`); 2023/2024 values re-checked
  against previously verified observations (85,954 / 88,101).
- **MMDA:** one unified observation table. Numeric text is parsed
  (thousands separators, parenthesized negatives like `(94)`, and PDF
  float-lookalikes like `89740.0`). `record_type` distinguishes detail,
  section/subtotal, and grand-total rows; `is_total` flags aggregate rows.
  Baseline year is 2013 for all tables except Table 4 (2017). Growth math
  and category sums are re-verified for every table.
- **OSM:** OSM tags flattened into typed columns; `lanes` is a nullable
  integer; geometries stored as WKT text (`LINESTRING` / `POINT`,
  EPSG:4326). Row counts and `osm_id` uniqueness are checked against the
  Bronze metadata (`218,966` roads, `5,139` stops). Full original tag sets
  remain in the Bronze GeoJSON.

## 4. Processing modules

All under `processing/silver/` (run from the repository root):

| Module | Purpose |
|---|---|
| `common.py` | Path helpers, SHA-256, Bronze CSV/JSON readers, latest-snapshot selection |
| `build_silver_psa.py` | PSA wide CSV → tidy long Parquet + provenance |
| `build_silver_mmda.py` | MMDA Tables 1–7 → unified observation Parquet + sum/growth checks |
| `build_silver_osm.py` | OSM GeoJSON → Parquet (streamed, WKT geometry) |
| `run_silver.py` | Orchestrator; writes `data/silver/silver_manifest.json` |
| `validate_silver.py` | Re-reads every Parquet file and re-asserts all quality rules |

## 5. Execution record (2026-12-11)

```
python processing/silver/run_silver.py
PSA SILVER BUILT   7 rows
MMDA SILVER BUILT  79 rows (Tables 1-7, sums ok, growth math ok)
OSM SILVER BUILT   218,966 roads / 5,139 stops (counts match Bronze metadata)
SILVER MANIFEST    data/silver/silver_manifest.json

python processing/silver/validate_silver.py
PSA / MMDA / OSM SILVER VALIDATED - PASSED
MANIFEST CHECK - all 4 Parquet files exist, sizes match
```

## 6. Dependencies

Added to `requirements.txt`: `pandas` and `pyarrow` (Silver processing).

## 7. Guardrails honored

- **No PSA API requests were made** for this phase; the PSA dataset was
  built solely from the preserved Bronze CSV and metadata snapshot.
- No PBF downloads and no PDF re-extractions.
- No values were estimated or invented; every figure traces to a Bronze
  file recorded in the manifest.

## 8. Next stage

Gold modeling (warehouse marts / analytical views over these Silver
datasets, e.g. PostgreSQL + dbt) is the next pipeline stage.
