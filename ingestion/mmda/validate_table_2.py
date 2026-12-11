
import pdfplumber

from pathlib import Path


PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)


def to_number(value):

    value = value.replace(",", "").strip()

    if value.startswith("(") and value.endswith(")"):
        value = "-" + value[1:-1]

    return int(value)


def validate_table_2():

    with pdfplumber.open(PDF_PATH) as pdf:
        table = pdf.pages[0].extract_tables()[1]

    # Remove the two header rows
    data_rows = table[2:]

    # Identify road classification totals
    classification_totals = [
        row for row in data_rows
        if row[0] in [
            "Circumferential\nRoads total",
            "Radial Roads\ntotal"
        ]
    ]

    # Identify vehicle records
    vehicle_records = [
        row for row in data_rows
        if row[0] in [
            "Car", "PUJ", "PUB", "Truck",
            "Trailer", "Motorcycles", "Tricycles"
        ]
    ]

    # Identify Other and Grand Total
    other_records = [
        row for row in data_rows
        if row[0] == "Other"
    ]

    grand_total = [
        row for row in data_rows
        if row[0] == "GRAND TOTAL"
    ]

    print("TABLE 2 VALIDATION")
    print("=" * 50)

    print("Classification totals:", len(classification_totals))
    print("Vehicle records:", len(vehicle_records))
    print("Other records:", len(other_records))
    print("Grand total rows:", len(grand_total))

    # Validate expected structure
    assert len(data_rows) == 18
    assert len(classification_totals) == 2
    assert len(vehicle_records) == 14
    assert len(other_records) == 1
    assert len(grand_total) == 1

    # Validate vehicle subtotals against classification totals
    expected_vehicle_types = [
        "Car", "PUJ", "PUB", "Truck",
        "Trailer", "Motorcycles", "Tricycles"
    ]

    for total_row, start_index in [
        (classification_totals[0], 1),
        (classification_totals[1], 9)
    ]:

        vehicle_rows = data_rows[start_index:start_index + 7]

        for index, vehicle in enumerate(vehicle_rows):
            assert vehicle[0] == expected_vehicle_types[index]

        for column in [1, 2]:

            calculated_total = sum(
                to_number(row[column])
                for row in vehicle_rows
            )

            reported_total = to_number(total_row[column])

            assert calculated_total == reported_total, (
                f"Vehicle subtotal mismatch: {total_row[0]}, "
                f"column {column}"
            )

    print("Vehicle subtotal calculations: PASSED")

    # Validate growth volume for all rows
    growth_mismatches = []

    for row in data_rows:

        aadt_2013 = to_number(row[1])
        aadt_2023 = to_number(row[2])
        reported_growth = to_number(row[3])

        calculated_growth = aadt_2023 - aadt_2013

        if calculated_growth != reported_growth:
            growth_mismatches.append(row[0])

    assert len(growth_mismatches) == 0, (
        f"Growth mismatches found: {growth_mismatches}"
    )

    print("Growth volume calculations: PASSED")

    # Validate growth percentages
    percentage_mismatches = []

    for row in data_rows:

        aadt_2013 = to_number(row[1])
        aadt_2023 = to_number(row[2])
        reported_percentage = float(
            row[4].replace("(", "-").replace(")", "")
        )

        calculated_percentage = (
            (aadt_2023 - aadt_2013) / aadt_2013
        ) * 100

        if round(calculated_percentage, 1) != reported_percentage:
            percentage_mismatches.append(row[0])

    assert len(percentage_mismatches) == 0, (
        f"Growth percentage mismatches found: {percentage_mismatches}"
    )

    print("Growth percentage calculations: PASSED")

    # Validate grand total
    total = grand_total[0]

    total_2013 = to_number(total[1])
    total_2023 = to_number(total[2])
    total_growth = to_number(total[3])

    assert total_2023 - total_2013 == total_growth

    print("Grand total calculation: PASSED")
    print("Table 2 structural validation: PASSED")


if __name__ == "__main__":
    validate_table_2()
