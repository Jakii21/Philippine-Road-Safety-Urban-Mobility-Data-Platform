import pdfplumber
from pathlib import Path

PDF_PATH = Path(r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf")

with pdfplumber.open(PDF_PATH) as pdf:
    # Page 0 - Table 1
    print("=== PAGE 0 (Table 1: AADT by Major Thoroughfare) ===")
    table = pdf.pages[0].extract_tables()[0]
    print(f"Total rows: {len(table)}")
    for i, row in enumerate(table[:5]):
        print(f"Row {i}: {row}")
    print()

    # Page 1
    print("=== PAGE 1 ===")
    tables = pdf.pages[1].extract_tables()
    print(f"Tables found: {len(tables)}")
    for i, t in enumerate(tables[:2]):
        if t:
            print(f"Table {i}: {len(t)} rows")
            print(f"  Header: {t[0]}")
    print()

    # Page 2
    print("=== PAGE 2 ===")
    tables = pdf.pages[2].extract_tables()
    print(f"Tables found: {len(tables)}")
    for i, t in enumerate(tables[:2]):
        if t:
            print(f"Table {i}: {len(t)} rows")
            print(f"  Header: {t[0]}")
    pdf.close()
