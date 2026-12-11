
import pdfplumber

from pathlib import Path


PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)


def inspect_table_1():

    if not PDF_PATH.exists():
        print("PDF file not found.")
        return

    with pdfplumber.open(PDF_PATH) as pdf:

        page = pdf.pages[0]

        tables = page.extract_tables()

        if not tables:
            print("No tables detected on Page 1.")
            return

        table_1 = tables[0]

        print("TABLE 1: AADT BY MAJOR THOROUGHFARE")
        print("=" * 60)

        print("Page:", 1)
        print("Total rows:", len(table_1))
        print("Total columns:", max(len(row) for row in table_1))

        for row_number, row in enumerate(table_1, start=1):

            print(f"Row {row_number}: {row}")


if __name__ == "__main__":
    inspect_table_1()
