# Pipeline Recovery & Rerun Guide

This document explains how to recover from a failed pipeline run and how
the pipeline behaves on safe reruns.

## Run sequence

`pipeline/run_pipeline.ps1` runs, in order:

| # | Step | Command | Idempotent? |
|---|------|---------|-------------|
| 1 | ingestion | `python ingestion/run_ingestion.py --run [--include-osm]` | Yes. MMDA extractors re-derive Bronze CSVs deterministically from the PDF; the Bronze manifest is refreshed with a new timestamp. OSM download only when `--include-osm` (or first run). PSA is never contacted (upstream HTTP 525; fallback Bronze dataset is used). |
| 2 | silver | `python processing/silver/run_silver.py` | Yes. Rebuilds all Silver parquet files from Bronze snapshots; `silver_manifest.json` is rewritten with SHA-256 digests. |
| 3 | gold-ddl | `python warehouse/ddl/apply_gold_ddl.py` | Yes. All objects use `IF NOT EXISTS`; the script wraps the DDL in one transaction. |
| 4 | gold-load-psa / mmda / osm | `python warehouse/loading/load_*.py` | Yes. Loaders replace or upsert row sets (MMDA replaces all rows transactionally; OSM uses a natural-key `UNIQUE (osm_id)` constraint; PSA uses an upsert on `(year, characteristic_code)`). Row counts after a clean load: 7 / 79 / 218,966 / 5,139. |
| 5 | dbt-build | `dbt build` in `road_safety_analytics/` | Yes. Views are recreated; table marts are DROP + CREATE; all tests re-run. |

## Logs and run-status record

- `logs/pipeline_<yyyyMMdd_HHmmss>.log` — full stdout/stderr of every
  step of the most recent run(s).
- `logs/pipeline_steps.txt` — one line per step with OK / FAILED /
  SKIPPED and duration; this is the run-status audit record.
- `road_safety_analytics/logs/dbt.log` — dbt's own log.
- `data/bronze/ingestion_manifest_*.json` and
  `data/silver/silver_manifest.json` — provenance of each layer.

## Recovering from a failed step

The runner stops at the first failed step and prints the step name plus
the log file location. Recovery by step:

- **ingestion failed**: check `data/bronze/ingestion_manifest_*.json`
  for which source failed and its `blocked_reason` / `tail` output.
  MMDA: verify the PDF path. OSM: re-run with `-IncludeOsm` and network
  access. Then re-run the pipeline from this step; all later steps
  rebuild deterministically.
- **silver failed**: the failure output names the dataset. Fix the
  Bronze input (or its absence) and re-run from `silver`. Silver never
  writes partially: manifests are written last.
- **gold-ddl failed**: the DDL apply is one transaction — a failure
  rolls back completely, so no partial schema state. Re-run the same
  step.
- **gold-load-* failed**: loaders are transactional; a failure leaves
  the previous Gold state intact. Re-run the same loader.
- **dbt-build failed**: read the failed test/model name in the log.
  `dbt build --select <node>` re-runs only that node and its
  downstream; never "fix" a failure by editing validated Gold data.
- **Partial Gold table**: if a load was killed mid-way and you suspect
  torn state, re-run that loader; each loader reconciles against the
  Silver source (MMDA replaces all rows, OSM upserts by `osm_id`, PSA
  upserts on the natural key).

## Safe-rerun guarantees

- Re-running `dbt build` twice changes no data (verified: second run
  reports the same PASS/counts, `REUSED`/`NO-OP` as expected).
- Re-running Gold loaders does not change row counts: the MMDA loader
  truncates-and-loads within one transaction; the OSM loaders upsert on
  `UNIQUE (osm_id)`; the PSA loader upserts on `(year,
  characteristic_code)`.
- The pipeline never modifies Bronze files in place; ingestion writes
  new timestamped outputs and the Bronze manifest.

## What is NOT automated (yet)

- External retry with back-off for unreliable sources: the runner runs
  each step exactly once; re-run the pipeline manually on transient
  failures (the OSM PBF download is the only network-dependent step,
  and it only runs with `-IncludeOsm`).
- An orchestrator (Airflow/Prefect) and a GitHub Actions check:
  `.github/workflows/dbt-validation.yml` runs `dbt build` against a
  clean PostGIS database on every push/PR as the fast deterministic
  gate; full-data tests run locally via this pipeline script.
