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

Multi-year API requests encountered:

**HTTP 525 — Cloudflare SSL handshake failure**

The error indicates a problem establishing the connection between Cloudflare and the PSA origin server. It does not, by itself, indicate an error in the Python extraction code.

The seven-year extraction remains pending.

## 5. Current Extraction Status

| Item | Status |
|---|---|
| Metadata retrieval | Completed |
| Single-year CSV test | Successful |
| Seven-year configuration | Completed |
| Local syntax validation | Completed |
| Seven-year API extraction | Pending |
| Raw seven-year CSV | Pending |
| Seven-year data validation | Pending |

## 6. Next Actions

When the PSA API becomes available:

1. Execute `ingestion/psa/extract_psa.py`.
2. Confirm the API returns a valid CSV response.
3. Check that the CSV contains all requested years, 2018–2024.
4. Verify that every year has a valid observation.
5. Check for missing values, malformed records, and duplicates.
6. Preserve the original CSV response and extraction metadata.
7. Record the extraction result before proceeding to Silver processing.

## 7. Important Data Handling Rules

- Do not invent or estimate missing observations.
- Do not treat missing values as zero.
- Preserve the original API response.
- Record extraction timestamps and source information.
- Do not consider the seven-year extraction complete until all requested years have been validated.