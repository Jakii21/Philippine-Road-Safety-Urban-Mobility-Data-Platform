
"""Build the PSA road-crash Silver dataset from the Bronze CSV snapshot.

Converts the wide API response (years as columns) into a tidy long table:
one row per year, with provenance. Never calls the PSA API.
"""

import pandas as pd

from common import PROJECT_ROOT, SILVER_DIR, latest_bronze, read_bronze_rows, read_metadata

EXPECTED_YEARS = [2018, 2019, 2020, 2021, 2022, 2023, 2024]
CHARACTERISTIC_CODE = "0"
CHARACTERISTIC_LABEL = "Number of Road Crash Incidents/Cases"

# Previously verified observations (see docs/PSA_INGESTION_STATUS.md):
# 2023 was verified on 2026-12-10; 2024 was verified by the 2026-12-11 probe.
KNOWN_VERIFIED = {2023: 85954, 2024: 88101}

OUTPUT_NAME = "psa_road_crashes.parquet"


def psa_metadata_name(csv_name):
    return csv_name.replace("psa_road_crashes_", "psa_metadata_").replace(
        ".csv", ".json"
    )


def build_psa_silver():
    csv_path, metadata_path = latest_bronze(
        "data/bronze/psa/psa_road_crashes_*.csv", psa_metadata_name
    )
    metadata = read_metadata(metadata_path)
    header, rows = read_bronze_rows(csv_path)

    year_columns = [col.strip().strip('"') for col in header[1:]]
    assert [int(year) for year in year_columns] == EXPECTED_YEARS, (
        f"Year columns mismatch: {year_columns}"
    )

    records = []
    for row in rows:
        characteristic = row[0].strip().strip('"')
        assert characteristic == CHARACTERISTIC_LABEL, (
            f"Unexpected characteristic row: {row[0]!r}"
        )

        for year, cell in zip(EXPECTED_YEARS, row[1:]):
            crash_count = int(cell.strip().strip('"'))
            assert crash_count > 0, f"Non-positive count for {year}: {crash_count}"
            if year in KNOWN_VERIFIED:
                assert crash_count == KNOWN_VERIFIED[year], (
                    f"{year} value {crash_count} differs from verified "
                    f"{KNOWN_VERIFIED[year]}"
                )
            records.append(
                {
                    "year": year,
                    "characteristic_code": CHARACTERISTIC_CODE,
                    "characteristic_label": characteristic,
                    "crash_count": crash_count,
                    "source_file": csv_path.name,
                    "source_dataset": metadata.get("dataset"),
                    "api_url": metadata.get("api_url"),
                    "extracted_at": metadata.get("extracted_at"),
                }
            )

    frame = pd.DataFrame(records)
    assert len(frame) == len(EXPECTED_YEARS)
    assert sorted(frame["year"]) == EXPECTED_YEARS

    output = SILVER_DIR / "psa" / OUTPUT_NAME
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(output, engine="pyarrow", index=False)
    print(f"PSA SILVER BUILT: {output} ({len(frame)} rows)")
    return frame, {
        "csv_file": csv_path.name,
        "metadata_file": metadata_path.name,
        "rows": len(frame),
        "output": output.relative_to(PROJECT_ROOT).as_posix(),
    }


if __name__ == "__main__":
    build_psa_silver()
