
"""Re-read every Silver Parquet file and re-assert its quality rules.

Run after run_silver.py to prove the outputs are intact and consistent.
Performs no external requests.
"""

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import PROJECT_ROOT, SILVER_DIR  # noqa: E402


def read(name):
    return pd.read_parquet(SILVER_DIR / name, engine="pyarrow")


def validate_psa():
    frame = read("psa/psa_road_crashes.parquet")
    assert len(frame) == 7, f"PSA rows: {len(frame)}"
    assert sorted(frame["year"]) == list(range(2018, 2025))
    assert frame["crash_count"].dtype.kind == "i"
    assert (frame["crash_count"] > 0).all()
    assert frame.loc[frame["year"] == 2023, "crash_count"].iloc[0] == 85954
    assert frame.loc[frame["year"] == 2024, "crash_count"].iloc[0] == 88101
    assert frame["source_file"].notna().all()
    assert frame["extracted_at"].notna().all()
    print(f"PSA SILVER VALIDATED: 7 rows, years 2018-2024, provenance ok")
    return frame


def validate_mmda():
    frame = read("mmda/mmda_aadt_observations.parquet")

    expected_rows = {1: 21, 2: 18, 3: 8, 4: 8, 5: 8, 6: 8, 7: 8}
    for table_number, count in expected_rows.items():
        observed = (frame["source_table"] == table_number).sum()
        assert observed == count, (
            f"Table {table_number}: {observed} rows, expected {count}"
        )

    for field in ("aadt_baseline", "aadt_2023", "growth_volume"):
        assert frame[field].notna().all(), f"{field} has nulls"

    # Growth arithmetic must hold row by row.
    for record in frame.to_dict("records"):
        assert record["growth_volume"] == record["aadt_2023"] - record[
            "aadt_baseline"
        ], f"Growth mismatch: {record}"

    # Cross-table consistency: the overall-scope 2023 grand totals
    # (tables 1, 2, 3) all equal 3,634,233.
    grand_totals = frame[
        frame["record_type"].isin({"grand_total"})
        & frame["source_table"].isin([1, 2, 3])
    ]
    assert set(grand_totals["aadt_2023"]) == {3634233}, (
        "MMDA overall 2023 grand totals disagree"
    )
    table4_total = frame[
        (frame["source_table"] == 4) & (frame["record_type"] == "grand_total")
    ].iloc[0]
    assert table4_total["aadt_2023"] == 3634233
    assert table4_total["baseline_year"] == 2017

    print(f"MMDA SILVER VALIDATED: {len(frame)} rows, 7 tables, math ok")
    return frame


def validate_osm():
    roads = read("openstreetmap/roads.parquet")
    stops = read("openstreetmap/transport_stops.parquet")

    assert len(roads) == 218966, f"Roads rows: {len(roads)}"
    assert len(stops) == 5139, f"Stops rows: {len(stops)}"
    assert roads["osm_id"].is_unique
    assert stops["osm_id"].is_unique
    assert roads["geometry_wkt"].str.startswith("LINESTRING").all()
    assert stops["geometry_wkt"].str.startswith("POINT").all()
    assert roads["highway"].notna().all()
    assert roads["osm_id"].dtype.kind == "i"
    print(
        f"OSM SILVER VALIDATED: {len(roads)} roads, "
        f"{len(stops)} stops, geometries ok"
    )
    return roads, stops


def validate_manifest():
    manifest = json.loads((SILVER_DIR / "silver_manifest.json").read_text(encoding="utf-8"))
    for name, dataset in manifest["datasets"].items():
        if "rows" in dataset:
            output = Path(PROJECT_ROOT / dataset["output"])
            assert output.exists(), f"Manifest output missing: {output}"
            assert output.stat().st_size == dataset["bytes"]
            print(f"MANIFEST CHECK {name}: {output.name} "
                  f"({dataset['rows']} rows) exists and size matches")


def validate_silver():
    print("SILVER VALIDATION STARTED")
    print("=" * 50)
    validate_psa()
    validate_mmda()
    validate_osm()
    validate_manifest()
    print("=" * 50)
    print("SILVER VALIDATION PASSED")


if __name__ == "__main__":
    validate_silver()
