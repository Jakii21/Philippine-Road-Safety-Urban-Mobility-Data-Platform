# PSA Ingestion Module Documentation
# Philippine Road Safety & Urban Mobility Data Platform
# Project Period: 2018-2024

## Overview
This module handles the extraction of road safety data from the Philippine Statistics Authority (PSA) OpenSTAT portal.
The data source is TABLE 17.9: "Road Crash Incidents in Metro Manila: 2018 to 2024".

## Current Configuration

### Year Extraction Settings
- **YEARS**: ["0", "1", "2", "3", "4", "5", "6"]
- **Mapping**: Index 0=2018, 1=2019, 2=2020, 3=2021, 4=2022, 5=2023, 6=2024
- **Total years extracted**: 7 years (2018-2024 inclusive)
- **Previous setting**: YEARS = ["5"] (only 2023)

### Characteristics Extraction
- **CHARACTERISTICS**: ["0"]
- **Meaning**: Index 0 = "Number of Road Crash Incidents/Cases"
- **Option to extract all**: Could be expanded to include all characteristic codes

### API Configuration
- **API URL**: https://openstat.psa.gov.ph:443/PXWeb/api/v1/en/DB/3S/C17/0081H2BRCI0.px
- **Method**: POST with JSON payload
- **Response format**: CSV
- **Timeout**: 90 seconds
- **Max retries**: 3 (with exponential backoff: 2, 4, 8 seconds)

## Error Handling
- **PSA Error 525**: Connection issues - avoid unnecessary requests when this persists
- **Retry logic**: Exponential backoff (2^attempt seconds) between retries
- **Failure modes**: RequestException, ValueError (empty response, unexpected format)

## File Output Structure

### Bronze Layer (data/bronze/psa/)
1. **psa_road_crashes_{timestamp}.csv** - Raw CSV data from PSA
2. **psa_metadata_{timestamp}.json** - Extraction metadata including:
   - source: "PSA OpenSTAT"
   - dataset: "TABLE 17.9 Road Crash Incidents in Metro Manila"
   - api_url: Full API endpoint
   - extracted_at: ISO timestamp
   - characteristics: Extracted characteristic codes
   - years: Extracted year indices
   - csv_file: Output CSV filename
   - extraction_status: "success" or error details

## Extraction Logic

### build_payload() Function
Constructs the API query payload with:
- `query`: Array of dimension selections (Characteristics, Year)
- `response`: Format specification ("csv")

### request_psa_data() Function
- Sends POST request to PSA API
- Implements retry logic with exponential backoff (2^attempt seconds)
- Validates response format (must contain "csv")
- **New**: Validates CSV contains statistical observations (at least 2 rows: header + data)
- Returns raw CSV text or None on failure

### CSV Validation (New)
Inside request_psa_data(), immediately before return response.text:
```python
csv_reader = csv.reader(response.text.splitlines())
csv_rows = list(csv_reader)

if len(csv_rows) < 2:
    raise ValueError("CSV contains no statistical observations.")

print("CSV validation successful.")
print("Number of CSV rows:", len(csv_rows) - 1)
```
This uses the existing `csv` import to verify the response contains actual data observations.

### save_raw_data(csv_data) Function
- Creates output directory if needed
- Writes CSV file with UTF-8-SIG encoding (for Excel compatibility)
- Writes metadata JSON file
- Prints success confirmation

### run_ingestion() Function
- Main entry point for the extraction pipeline
- Prints status messages
- Handles errors gracefully

## Phase Documentation

### Phase 1: Validate Ingestion Module Behavior
- ✓ Completed: Reviewed current YEARS = ["5"] (only 2023)
- ✓ Documented current behavior and limitations
- ✓ Identified need to extract all 7 years (2018-2024)

### Phase 2: Update YEARS Configuration for All 7 Years
- ✓ Completed: Changed YEARS from ["5"] to ["0", "1", "2", "3", "4", "5", "6"]
- ✓ Added comprehensive documentation in the file
- ✓ Preserved fallback configuration for 2023-2024

### Phase 3: Test Extraction Logic (Without PSA Server)
- ⚠ Skipped: PSA server returning Error 525
- ✓ Documented that unnecessary requests should be avoided
- ✓ Plan to test with existing bronze data when server is available

### Phase 4: Complete PSA Extraction for All Seven Years (2018-2024)
- ✓ Configuration updated to extract all years
- ✓ Documentation created in INGESTION_MODULE_DOCUMENTATION.md
- ✓ Ready for execution when PSA server is available

## Next Steps (When PSA Server is Available)

1. Run: `python ingestion/psa/Extract_psa.py`
2. Verify output in `data/bronze/psa/` directory
3. Check that CSV contains data for all 7 years (2018-2024)
4. Validate metadata includes correct year information
5. If Error 525 persists, implement request throttling or caching

## Notes
- The PSA server has been returning Error 525 (Service Unavailable)
- Per instructions, avoid unnecessary requests while this issue persists
- All configuration changes are documented and reversible
- The YEARS parameter maps PSA API indices to calendar years

## MMDA AADT Ingestion (Tables 1-7)

All seven MMDA tables from `MMDA AADT Report.pdf` have Bronze outputs in `data/bronze/mmda/` (timestamped CSV + metadata JSON per run):

| Table | Content | Extractor | Validator |
|---|---|---|---|
| 1 | AADT by thoroughfare (radial/circumferential/other) | `ingestion/mmda/save_table_1_bronze.py` | `validate_table_1.py` |
| 2 | AADT by vehicle type (road-class subtotals) | `ingestion/mmda/save_table_2_bronze.py` | `validate_table_2.py` |
| 3 | AADT by vehicle type (overall) | `ingestion/mmda/save_table_3_bronze.py` | `validate_table_3.py` |
| 4 | AADT by vehicle purpose (2017 vs 2023) | `ingestion/mmda/save_table_4_bronze.py` | `validate_table_4.py` |
| 5 | Commonwealth Avenue by vehicle type | `ingestion/mmda/save_table_5_bronze.py` | `validate_table_5.py` |
| 6 | EDSA by vehicle type | `ingestion/mmda/save_table_6_bronze.py` | `validate_table_6.py` |
| 7 | Quezon Avenue by vehicle type | `ingestion/mmda/save_table_7_bronze.py` | `validate_table_7.py` |

Tables 4-7 share `ingestion/mmda/extract_aadt_tables.py`: the PDF overlays multiple text layers on page 2, so rows are reconstructed from Calibri word tokens inside a fixed crop region and only written to Bronze after per-row growth-math and category-sum validation (no value is estimated).

## Ingestion Runner / Manifest

`ingestion/run_ingestion.py` enumerates every source and its Bronze outputs:

```powershell
# Build the manifest from existing outputs (no API calls):
.\venv\Scripts\python.exe ingestion\run_ingestion.py

# Run all MMDA extractors + validators, then write the manifest:
.\venv\Scripts\python.exe ingestion\run_ingestion.py --run

# Download/extract OSM (~590 MB PBF) and validate it:
.\venv\Scripts\python.exe ingestion\run_ingestion.py --run --include-osm

# PSA stays skipped (HTTP 525) unless explicitly requested:
.\venv\Scripts\python.exe ingestion\run_ingestion.py --run --include-psa
```

Each run writes `data/bronze/ingestion_manifest_<timestamp>.json` recording per-source provenance (provider, dataset, extractor, validator, run status) and every Bronze output with its row count and extraction metadata.

## OpenStreetMap Ingestion

OpenStreetMap is ingested from the Geofabrik Philippines PBF extract and filtered to an approximate Metro Manila (NCR) bounding box. The raw PBF is preserved with a SHA-256 checksum; all `highway=*` ways intersecting the study area and public transport stop nodes inside it are written to GeoJSON with every original OSM tag preserved.

| Component | Path |
|---|---|
| Download + checksum | `ingestion/osm/download_philippines_pbf.py` |
| Metro Manila extraction | `ingestion/osm/extract_metro_manila.py` |
| Full entry point | `ingestion/osm/run_osm_ingestion.py` |
| Validator | `ingestion/osm/validate_osm.py` |
| Shared config | `ingestion/osm/osm_common.py` |
| Status / licensing notes | `docs/OSM_INGESTION_STATUS.md` |

```powershell
# Download (only if no snapshot exists) + extract:
.\venv\Scripts\python.exe ingestion\osm\run_osm_ingestion.py

# Validate the snapshot and extracted layers:
.\venv\Scripts\python.exe ingestion\osm\validate_osm.py
```

Outputs land in `data/bronze/openstreetmap/philippines/retrieved_at=YYYY-MM-DD/` (raw PBF + metadata) and `data/bronze/openstreetmap/metro_manila/retrieved_at=YYYY-MM-DD/` (`roads.geojson`, `transport_stops.geojson`, `feature_summary.csv`, metadata). The raw PBF and GeoJSON files are ignored by Git; metadata is retained for provenance.