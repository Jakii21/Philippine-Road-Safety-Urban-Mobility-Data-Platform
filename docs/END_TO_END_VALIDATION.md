# End-to-End Validation Record

Validated: 2026-12-20 (live run, `road_safety_postgres` container).
All figures below were re-queried on this date, not copied from an
earlier report.

## 1. Source → Bronze → Silver → Gold → dbt chain

| Stage | Artifact | Check | Result |
|---|---|---|---|
| Bronze | `data/bronze/{psa,mmda,openstreetmap}/...` + `ingestion_manifest_*.json` | Files present, manifest written | OK |
| Silver | `data/silver/**/*.parquet` + `silver_manifest.json` (SHA-256 provenance) | 3 datasets, digests recorded | OK |
| Gold DDL | `warehouse/ddl/apply_gold_ddl.py` | `IF NOT EXISTS`, single transaction | OK |
| Gold | `gold.*` tables | Row counts (below) | OK |
| dbt staging | 4 views in `analytics` | 21 structural tests passed earlier; re-run inside `dbt build` | OK |
| dbt marts | 4 tables in `analytics` | 64/64 tests PASS, `dbt build` completed successfully | OK |

## 2. Gold row counts (established QA baselines)

| Table | QA baseline | Live count 2026-12-20 | Match |
|---|---:|---:|:---:|
| `gold.fact_crash_statistics` | 7 | 7 | yes |
| `gold.fact_aadt_observations` | 79 | 79 | yes |
| `gold.dim_road_segment` | 218,966 | 218,966 | yes |
| `gold.dim_transport_stop` | 5,139 | 5,139 | yes |

Staging views carry the same counts:
`analytics.stg_psa__crash_statistics` = 7,
`analytics.stg_mmda__aadt_observations` = 79,
`analytics.stg_osm__road_segments` = 218,966,
`analytics.stg_osm__transport_stops` = 5,139.

## 3. Mart reconciliation

| Mart | Grain | Rows | Reconciliation |
|---|---|---:|---|
| `mart_annual_crash_trends` | (year, characteristic_code) | 7 | Row count and per-row crash counts equal the PSA staging values; YoY change equals staging `year-1` lag — enforced by `psa_crash_trends_reconcile_with_source` (PASS) |
| `mart_aadt_traffic_comparison` | (source_table, source_row) | 79 | 1:1 with MMDA staging; detail totals tie to grand totals for tables 1, 3, 5–7; Table 4 subtotals tie to its grand total (`aadt_detail_not_double_counted` PASS); growth volume/percentage recompute ties to source on all 79 rows at the source's 1-decimal precision (`aadt_growth_reconciles_with_source` PASS) |
| `mart_road_network_summary` | (highway, oneway_class) | 79 | `SUM(segment_count)` = 218,966 = staging count (`osm_summaries_reconcile_with_staging` PASS); grain uniqueness (`osm_summary_mart_grains_are_unique` PASS); percentage columns within 0–100 (PASS) |
| `mart_transport_stop_summary` | (stop_kind, public_transport_class) | 12 | `SUM(stop_count)` = 5,139 = staging count (same test, PASS); grain uniqueness and ranges PASS |

Citywide AADT tie-out (grand_total rows): tables 1, 2, 3, and 4
independently report 2023 citywide AADT of **3,634,233 veh/day**,
with 2013 baselines of 2,535,078 (tables 1–3) and a 2017 baseline of
2,699,051 (table 4). Negative growth rows (29 total) are preserved,
e.g. Table 4 Public subtotal: 418,927 → 284,731 (−134,196, −32.0%).

## 4. Rerun behaviour

- `dbt build` executed back-to-back twice: both runs finished
  `PASS=64 WARN=0 ERROR=0`, no data drift.
- `load_psa_crash_statistics.py` and `load_mmda_aadt_observations.py`
  re-executed: both reported COMPLETED and Gold counts remained
  7 / 79 (idempotent upsert / transactional replace).
- OSM loaders upsert on `UNIQUE (osm_id)`; re-running them after a
  killed load is safe (documented in `docs/PIPELINE_RECOVERY.md`).

## 5. Source limitations

- **PSA API access**: the PSA OpenSTAT API returns HTTP 525
  (Cloudflare SSL failure), so live extraction is blocked. The Bronze
  PSA layer uses the available fallback dataset (aggregated Table 17.9
  values, Metro Manila, 2018–2024); see `docs/PSA_INGESTION_STATUS.md`
  and the manifest `blocked_reason`. No values were invented; the
  fallback is recorded in the Bronze manifest.
- **MMDA AADT**: extracted from the MMDA AADT report PDF via the CPBRD
  Congress report; comparison pairs are 2013/2017 → 2023 (table 4 uses
  2017 as its baseline). Percentages are published at one decimal
  place.
- **OSM**: Geofabrik Philippines extract filtered to the Metro Manila
  study bbox; attributes (`surface`, `lanes`, `maxspeed`) are sparse by
  nature of OSM tagging — summaries therefore report coverage
  percentages instead of assuming completeness.
- **Crash statistics**: PSA aggregates are annual and Metro-Manila
  only; no crash-location geometry is available in this dataset.

## 6. Reporting periods and geographic coverage

| Dataset | Period | Coverage |
|---|---|---|
| PSA crash statistics | 2018–2024 (annual) | Metro Manila (NCR) |
| MMDA AADT | 2013/2017 → 2023 comparisons | Metro Manila road network (7 source tables: citywide, road/vehicle cuts, thoroughfare cuts) |
| OSM road segments | Extract retrieved at ingest (`loaded_at` recorded per row) | Metro Manila study bbox, highway=* ways |
| OSM transport stops | Same extract | Metro Manila study bbox, public-transport stop nodes |

## 7. Remaining manual items

- `dbt docs generate` / `dbt docs serve` output screenshots for the
  portfolio (generated locally; the command itself is verified in CI).
- Dashboard tool selection and build (roadmap Phase F): the marts are
  BI-ready — point any connector at the four `analytics` tables.
