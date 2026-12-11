
import pdfplumber

from pathlib import Path


PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)


def validate_table_1():

    with pdfplumber.open(PDF_PATH) as pdf:

        table = pdf.pages[0].extract_tables()[0]

    # Remove the two header rows
    data_rows = table[2:]

    # Separate individual records and grand total
    records = [
        row for row in data_rows
        if row[1] is not None and row[0] != "GRAND TOTAL"
    ]

    grand_total = [
        row for row in data_rows
        if row[0] == "GRAND TOTAL"
    ]

    print("TABLE 1 VALIDATION")
    print("=" * 50)

    print("Individual thoroughfares:", len(records))
    print("Grand total rows:", len(grand_total))

    # Validate expected number of records
    assert len(records) == 20, "Unexpected number of thoroughfare records."
    assert len(grand_total) == 1, "Grand total row missing or duplicated."

    # Validate numerical growth for each road
       # Validate numerical growth for each road
    growth_mismatches = []

    for row in records:

        aadt_2013 = int(row[2].replace(",", ""))
        aadt_2023 = int(row[3].replace(",", ""))

        reported_growth = int(
            row[4].replace(",", "").replace("(", "-").replace(")", "")
        )

        calculated_growth = aadt_2023 - aadt_2013

        if calculated_growth != reported_growth:
            growth_mismatches.append(row[1])

    assert len(growth_mismatches) == 0, (
        f"Growth mismatches found: {growth_mismatches}"
    )

    print("Individual growth calculations: PASSED")


        # Validate growth percentage for each road
    percentage_mismatches = []

    for row in records:

        aadt_2013 = int(row[2].replace(",", ""))
        aadt_2023 = int(row[3].replace(",", ""))

        reported_percentage = float(row[5])

        calculated_percentage = (
            (aadt_2023 - aadt_2013) / aadt_2013
        ) * 100

        if round(calculated_percentage, 1) != reported_percentage:
            percentage_mismatches.append(row[1])

    assert len(percentage_mismatches) == 0, (
        f"Growth percentage mismatches found: {percentage_mismatches}"
    )

    print("Individual growth percentages: PASSED")

    # Validate grand total
    total = grand_total[0]

    total_2013 = int(total[2].replace(",", ""))
    total_2023 = int(total[3].replace(",", ""))
    total_growth = int(total[4].replace(",", ""))

    assert total_2023 - total_2013 == total_growth

    print("\nGrand total calculation: PASSED")
    print("Table 1 structural validation: PASSED")


if __name__ == "__main__":
    validate_table_1()

