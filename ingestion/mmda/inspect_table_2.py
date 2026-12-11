
import pdfplumber

from pathlib import Path


PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)


def inspect_table_2():

    with pdfplumber.open(PDF_PATH) as pdf:

        # Table 2 is the second extracted table on page 1
        table = pdf.pages[0].extract_tables()[1]

    print("TABLE 2: AADT BY ROAD TYPE AND VEHICLE TYPE")
    print("=" * 60)

    print("Total rows:", len(table))
    print("Total columns:", max(len(row) for row in table))

    for index, row in enumerate(table, start=1):

        print(f"Row {index}: {row}")


if __name__ == "__main__":
    inspect_table_2()
