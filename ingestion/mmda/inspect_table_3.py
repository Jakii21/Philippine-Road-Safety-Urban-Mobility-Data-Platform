
import pdfplumber

from pathlib import Path


PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)


def inspect_table_3():

    with pdfplumber.open(PDF_PATH) as pdf:

        # Table 3 is the first extracted table on page 2
        table = pdf.pages[1].extract_tables()[0]

    print("TABLE 3: AADT BY VEHICLE TYPE (OVERALL)")
    print("=" * 60)

    print("Total rows:", len(table))
    print("Total columns:", max(len(row) for row in table))

    for index, row in enumerate(table, start=1):

        print(f"Row {index}: {row}")


if __name__ == "__main__":
    inspect_table_3()
