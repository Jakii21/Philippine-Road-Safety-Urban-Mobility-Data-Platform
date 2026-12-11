# PSA Ingestion Completion Phase — 2026-12-11

## Objective

Check whether the PSA OpenSTAT API has recovered from the HTTP 525 issue, and if so, complete the pending seven-year (2018–2024) Bronze ingestion of TABLE 17.9 road crash incidents in Metro Manila.

## Phase 1 — API availability probe

- Made a single minimal PSA request: characteristic `0` (Number of Road Crash
  Incidents/Cases) for year index `6` (2024), CSV format, 90 s timeout.
- Result: **HTTP 200**, `Content-Type: text/csv`, 2024 observation `88,101`.
- Conclusion: the API is available; the Error 525 condition no longer
  applies. No further probe requests were made.

## Phase 2 — Seven-year extraction

- Ran `python ingestion/psa/Extract_psa.py` (configured for
  `CHARACTERISTICS = ["0"]`, `YEARS = ["0".."6"]`).
- Succeeded on attempt 1 of 3; no retry/backoff needed.
- Outputs (Bronze layer):
  - `data/bronze/psa/psa_road_crashes_20261211_175538.csv`
  - `data/bronze/psa/psa_metadata_20261211_175538.json`

## Phase 3 — Data validation (per PSA_INGESTION_STATUS.md actions 2–5)

- Format note: the API returns years as **columns** (wide format), one row
  per characteristic.
- Observed values:

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|
| 116,906 | 121,771 | 65,032 | 58,447 | 71,891 | 85,954 | 88,101 |

Programmatic checks passed:

- All 7 requested year columns present, in order.
- Exactly 1 characteristic row; every observation positive and integer.
- No missing values, no malformed records, no duplicate observations.
- 2023 = 85,954 matches the previously verified observation; 2024 = 88,101
  matches the Phase 1 probe.
- Metadata JSON is consistent with the CSV (file name, status, year
  indices, extraction timestamp).

## Phase 4 — Documentation updates

- `docs/PSA_INGESTION_STATUS.md`:
  - Marked HTTP 525 as resolved on 2026-12-11.
  - Updated the extraction status table (all items Completed).
  - Recorded the seven-year results table and validation evidence.
  - Struck through completed next actions.
- Added this file as the phase record.

## Result

**PSA Bronze ingestion is complete.** The seven-year road-crash series is
preserved in Bronze with provenance metadata, validated, and documented.
The next pipeline stage is Silver processing (normalization to
long/tidy format and Parquet), which has not yet been implemented.

## Ingestion status across the project

| Source | Bronze status |
|---|---|
| PSA road crashes (2018–2024) | Complete (this phase) |
| MMDA AADT Tables 1–7 | Complete (2026-12-11 extraction) |
| OSM / Geofabrik (PBF → GeoJSON) | Complete (2026-12-11 extraction) |
