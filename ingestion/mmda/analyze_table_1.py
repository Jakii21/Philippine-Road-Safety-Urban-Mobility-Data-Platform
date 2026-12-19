import pdfplumber
from pathlib import Path

PDF_PATH = Path(r'C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf')

with pdfplumber.open(PDF_PATH) as pdf:
    table = pdf.pages[0].extract_tables()[0]
    print('Total rows:', len(table))
    print()
    for i, row in enumerate(table):
        print(f'Row {i}: length={len(row)}, values={row}')   
        