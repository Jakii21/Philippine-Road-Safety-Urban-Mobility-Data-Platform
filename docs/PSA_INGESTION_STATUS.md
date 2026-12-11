# PSA OpenSTAT Ingestion Status

## 1. Data Source

- **Provider:** Philippine Statistics Authority (PSA) OpenSTAT
- **Dataset:** Table 17.9 — Road Crash Incidents in Metro Manila: 2018 to 2024
- **Original data source:** MMDA / Metro Manila Accident Recording and Analysis System (MMARAS)
- **API format:** CSV
- **API method:** POST

## 2. Extraction Configuration

| Configuration | Value |
|---|---|
| Characteristic code | 0 |
| Characteristic | Number of Road Crash Incidents/Cases |
| Year range | 2018–2024 |
| Number of requested years | 7 |
| Timeout | 90 seconds |
| Maximum attempts | 3 |
| Retry delays | 2 and 4 seconds |

## 3. Completed Work

- Retrieved PSA dataset metadata successfully.
- Identified the available characteristics and year dimensions.
- Saved the metadata as `metadata.json`.
- Successfully tested a single-observation CSV request.
- Verified the 2023 observation: 85,954 road crash incidents/cases.
- Configured `extract_psa.py` to request all seven years.
- Added basic CSV response validation.
- Completed local syntax and configuration validation.

## 4. Current Issue

**Resolved 2026-12-11:** The PSA API probe returned HTTP 200 with a valid CSV
response (Cloudflare SSL handshake failure / HTTP 525 no longer observed).

## 5. Current Extraction Status

| Item | Status |
|---|---|
| Metadata retrieval | Completed |
| Single-year CSV test | Successful |
| Seven-year configuration | Completed |
| Local syntax validation | Completed |
| Seven-year API extraction | Completed 2026-12-11 |
| Raw seven-year CSV | Completed (`psa_road_crashes_20261211_175538.csv`) |
| Seven-year data validation | Completed |

### Seven-year extraction result

The API returns years as **columns** in wide format (one row per
characteristic):

| Year | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| Road crash incidents/cases | 116,906 | 121,771 | 65,032 | 58,447 | 71,891 | 85,954 | 88,101 |

Validation checks passed:

- All 7 requested year columns (2018–2024) are present.
- Every year has a positive, integer observation; no missing values.
- No malformed records and no duplicate observations.
- The 2023 value (85,954) matches the previously verified observation; the
  2024 value (88,101) matches the 2026-12-11 probe.
- Extraction metadata (`psa_metadata_20261211_175538.json`) records the
  source, API URL, year indices, characteristic codes, and timestamp.

## 6. Next Actions

1. ~~Execute `ingestion/psa/extract_psa.py`.~~ Done 2026-12-11.
2. ~~Confirm the API returns a valid CSV response.~~ Done 2026-12-11.
3. ~~Check that the CSV contains all requested years, 2018–2024.~~ Done 2026-12-11.
4. ~~Verify that every year has a valid observation.~~ Done 2026-12-11.
5. ~~Check for missing values, malformed records, and duplicates.~~ Done 2026-12-11.
6. ~~Preserve the original CSV response and extraction metadata.~~ Done 2026-12-11.
7. ~~Record the extraction result before proceeding to Silver processing.~~
   Done 2026-12-11 (this section + `docs/PSA_INGESTION_STATUS.md` updates).

**PSA Bronze ingestion is complete.** Silver processing of the seven-year
road-crash series is the next pipeline stage.

## 7. Important Data Handling Rules

- Do not invent or estimate missing observations.
- Do not treat missing values as zero.
- Preserve the original API response.
- Record extraction timestamps and source information.
- Do not consider the seven-year extraction complete until all requested
  years have been validated.