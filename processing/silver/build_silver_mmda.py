
"""Build the MMDA AADT Silver dataset from Bronze table snapshots.

Unifies Tables 1-7 into one typed observation table
(data/silver/mmda/mmda_aadt_observations.parquet) and re-verifies the
growth arithmetic and category sums that Bronze validation already
established. Never re-extracts the source PDF.
"""

import re

import pandas as pd

from common import (
    SILVER_DIR,
    latest_bronze,
    parse_aadt_value,
    parse_percentage,
    read_bronze_rows,
    read_metadata,
)

OUTPUT_NAME = "mmda_aadt_observations.parquet"
VEHICLE_TYPES = ("Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles")


def clean_label(value):
    """Normalize multi-line PDF labels into single-line strings."""

    text = re.sub(r"\s+", " ", str(value).strip())
    return text or None


def table_record(table, description, label, record_type, column_map, row,
                 section=None, category=None, **extras):
    """Build one Silver record from a Bronze CSV row."""

    values = {}
    for field, index in column_map.items():
        raw = row[index]
        if field == "growth_percentage":
            values[field] = parse_percentage(raw)
        else:
            values[field] = parse_aadt_value(raw)

    record = {
        "source_table": table,
        "table_description": description,
        "source_row": label,
        "record_type": record_type,
        "section": section,
        "category": category,
        "is_total": record_type in ("section_total", "subtotal", "grand_total"),
        "baseline_year": None,
        "aadt_baseline": values["aadt_baseline"],
        "aadt_2023": values["aadt_2023"],
        "growth_volume": values["growth_volume"],
        "growth_percentage": values["growth_percentage"],
        "road_class": None,
        "thoroughfare": None,
        "vehicle_type": None,
        "vehicle_purpose": None,
        "source_file": None,
        "extracted_at": None,
    }
    record.update(extras)
    return record


def check_growth_math(table):
    """growth_volume and growth_percentage must match the underlying values."""

    for record in table.to_dict("records"):
        expected_volume = record["aadt_2023"] - record["aadt_baseline"]
        assert record["growth_volume"] == expected_volume, (
            f"Growth mismatch table {record['source_table']} "
            f"row {record['source_row']!r}"
        )
        expected_pct = round(
            (record["aadt_2023"] - record["aadt_baseline"])
            / record["aadt_baseline"] * 100,
            1,
        )
        assert abs(record["growth_percentage"] - expected_pct) < 0.05, (
            f"Percentage mismatch table {record['source_table']} "
            f"row {record['source_row']!r}"
        )


def append(frame, table):
    return pd.concat([frame, table], ignore_index=True)


COLUMNS_1 = {"aadt_baseline": 2, "aadt_2023": 3, "growth_volume": 4,
             "growth_percentage": 5}
COLUMNS_27 = {"aadt_baseline": 1, "aadt_2023": 2, "growth_volume": 3,
              "growth_percentage": 4}


def build_table_1(frame):
    csv_path, metadata_path = latest_bronze("data/bronze/mmda/table_1_aadt_*.csv")
    metadata = read_metadata(metadata_path)
    _, rows = read_bronze_rows(csv_path)

    records = []
    for row in rows:
        road_class = clean_label(row[0])
        thoroughfare = clean_label(row[1])
        if road_class == "GRAND TOTAL":
            label, record_type = "GRAND TOTAL", "grand_total"
        else:
            label, record_type = thoroughfare, "detail"
        records.append(
            table_record(
                1, metadata["table_description"], label, record_type,
                COLUMNS_1, row, road_class=road_class,
                thoroughfare=thoroughfare, source_file=csv_path.name,
                extracted_at=metadata.get("extracted_at"),
            )
        )

    table = pd.DataFrame(records)
    table["baseline_year"] = 2013
    details = table[table["record_type"] == "detail"]
    total = table[table["record_type"] == "grand_total"].iloc[0]
    assert len(details) == 20, f"Table 1 detail rows: {len(details)}"
    assert details["aadt_baseline"].sum() == total["aadt_baseline"]
    assert details["aadt_2023"].sum() == total["aadt_2023"]
    check_growth_math(table)
    print(f"  Table 1: {len(table)} rows (20 details + grand total, sums ok)")
    return append(frame, table)


def build_table_2(frame):
    csv_path, metadata_path = latest_bronze("data/bronze/mmda/table_2_aadt_*.csv")
    metadata = read_metadata(metadata_path)
    _, rows = read_bronze_rows(csv_path)

    records = []
    section = None
    for row in rows:
        raw = row[0]
        label = clean_label(raw)

        if "Circumferential" in raw:
            section, record_type = "Circumferential Roads", "section_total"
        elif "Radial" in raw:
            section, record_type = "Radial Roads", "section_total"
        elif label == "GRAND TOTAL":
            record_type, section = "grand_total", None
        elif label == "Other":
            # Separate road bucket, not part of a road-class section.
            record_type, section = "detail", None
        else:
            record_type = "detail"

        records.append(
            table_record(
                2, metadata["table_description"], label, record_type,
                COLUMNS_27, row, section=section,
                vehicle_type=label if record_type == "detail" else None,
                source_file=csv_path.name,
                extracted_at=metadata.get("extracted_at"),
            )
        )

    table = pd.DataFrame(records)
    table["baseline_year"] = 2013

    for section_name in ("Circumferential Roads", "Radial Roads"):
        detail = table[
            (table["record_type"] == "detail") & (table["section"] == section_name)
        ]
        section_total = table[
            (table["record_type"] == "section_total")
            & (table["section"] == section_name)
        ].iloc[0]
        assert detail["aadt_baseline"].sum() == section_total["aadt_baseline"], (
            f"{section_name} baseline sum mismatch"
        )
        assert detail["aadt_2023"].sum() == section_total["aadt_2023"], (
            f"{section_name} 2023 sum mismatch"
        )

    check_growth_math(table)
    print(f"  Table 2: {len(table)} rows (sections + totals, sums ok)")
    return append(frame, table)


def build_vehicle_tables(frame, table_numbers, thoroughfares):
    """Tables 3, 5, 6, 7: AADT by vehicle type with a Total row.

    thoroughfares maps table number -> thoroughfare context label
    (None for the overall table).
    """

    for table_number in table_numbers:
        csv_path, metadata_path = latest_bronze(
            f"data/bronze/mmda/table_{table_number}_aadt_*.csv"
        )
        metadata = read_metadata(metadata_path)
        _, rows = read_bronze_rows(csv_path)
        thoroughfare = thoroughfares.get(table_number)

        records = []
        for row in rows:
            label = clean_label(row[0])
            record_type = "grand_total" if label == "Total" else "detail"
            records.append(
                table_record(
                    table_number, metadata["table_description"], label,
                    record_type, COLUMNS_27, row,
                    vehicle_type=None if record_type == "grand_total" else label,
                    thoroughfare=thoroughfare,
                    source_file=csv_path.name,
                    extracted_at=metadata.get("extracted_at"),
                )
            )

        table = pd.DataFrame(records)
        table["baseline_year"] = 2013
        detail = table[table["record_type"] == "detail"]
        total = table[table["record_type"] == "grand_total"].iloc[0]
        assert detail["aadt_baseline"].sum() == total["aadt_baseline"], (
            f"Table {table_number} baseline sum mismatch"
        )
        assert detail["aadt_2023"].sum() == total["aadt_2023"], (
            f"Table {table_number} 2023 sum mismatch"
        )
        check_growth_math(table)
        print(f"  Table {table_number}: {len(table)} rows (sums ok)")
        frame = append(frame, table)

    return frame



def build_table_4(frame):
    csv_path, metadata_path = latest_bronze("data/bronze/mmda/table_4_aadt_*.csv")
    metadata = read_metadata(metadata_path)
    _, rows = read_bronze_rows(csv_path)

    records = []
    for row in rows:
        label = clean_label(row[0])
        if label == "Total":
            record_type, category = "grand_total", None
        elif label in ("Private", "Public"):
            record_type, category = "subtotal", label
        else:
            record_type, category = "detail", "Public"

        records.append(
            table_record(
                4, metadata["table_description"], label, record_type,
                COLUMNS_27, row, category=category,
                vehicle_purpose=(
                    label if record_type in ("detail", "subtotal") else None
                ),
                source_file=csv_path.name,
                extracted_at=metadata.get("extracted_at"),
            )
        )

    table = pd.DataFrame(records)
    table["baseline_year"] = 2017
    subtotals = table[table["record_type"] == "subtotal"]
    total = table[table["record_type"] == "grand_total"].iloc[0]
    assert subtotals["aadt_baseline"].sum() == total["aadt_baseline"], (
        "Table 4 Private+Public baseline sum mismatch"
    )
    assert subtotals["aadt_2023"].sum() == total["aadt_2023"], (
        "Table 4 Private+Public 2023 sum mismatch"
    )
    check_growth_math(table)
    print(f"  Table 4: {len(table)} rows (baseline 2017, sums ok)")
    return append(frame, table)


def build_mmda_silver():
    frame = pd.DataFrame()
    frame = build_table_1(frame)
    frame = build_table_2(frame)
    frame = build_vehicle_tables(
        frame, (3, 5, 6, 7),
        {
            3: "Overall Metro Manila",
            5: "Commonwealth Avenue",
            6: "EDSA",
            7: "Quezon Avenue",
        },
    )
    frame = build_table_4(frame)

    ordered_columns = [
        "source_table", "table_description", "source_row", "record_type",
        "section", "category", "is_total", "road_class", "thoroughfare",
        "vehicle_type", "vehicle_purpose", "baseline_year", "aadt_baseline",
        "aadt_2023", "growth_volume", "growth_percentage", "source_file",
        "extracted_at",
    ]
    frame = frame[ordered_columns]

    output = SILVER_DIR / "mmda" / OUTPUT_NAME
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(output, engine="pyarrow", index=False)
    print(f"MMDA SILVER BUILT: {output} ({len(frame)} rows)")
    return frame


if __name__ == "__main__":
    build_mmda_silver()

