
import pdfplumber
import csv
import json

from pathlib import Path
from datetime import datetime


PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "data" / "bronze" / "mmda"

SOURCE_URL = (
    "https://cpbrd.congress.gov.ph/wp-content/uploads/2024/10/"
    "FF2024-38-Metro-Manila-Annual-Average-Daily-Traffic.pdf"
)


def save_table_1_bronze():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Extract Table 1 from PDF
    with pdfplumber.open(PDF_PATH) as pdf:
        table = pdf.pages[0].extract_tables()[0]

    # Remove the two header rows
    data_rows = table[2:]

    # Define CSV columns
    columns = [
        "road_class",
        "thoroughfare",
        "aadt_2013",
        "aadt_2023",
        "growth_volume",
        "growth_percentage"
    ]

    # Generate timestamp for this ingestion run
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    csv_path = OUTPUT_DIR / f"table_1_aadt_{timestamp}.csv"
    metadata_path = OUTPUT_DIR / f"table_1_metadata_{timestamp}.json"

    # Save extracted table as CSV
    with open(csv_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow(columns)
        writer.writerows(data_rows)

    # Save source metadata
    metadata = {
        "source_name": "MMDA AADT Report",
        "source_url": SOURCE_URL,
        "source_file": PDF_PATH.name,
        "report_title": (
            "Metropolitan Manila Annual Average Daily Traffic "
            "Statistics: 2013-2023"
        ),
        "table_number": 1,
        "table_description": "AADT by Major Thoroughfare",
        "source_page": 1,
        "extracted_at": datetime.now().isoformat(),
        "extracted_records": len(data_rows),
        "columns": columns,
        "extraction_method": "pdfplumber",
        "data_layer": "Bronze"
    }

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("TABLE 1 BRONZE EXTRACTION")
    print("=" * 50)
    print("CSV saved:", csv_path)
    print("Metadata saved:", metadata_path)
    print("Extracted rows:", len(data_rows))
    print("Extraction completed.")


if __name__ == "__main__":
    save_table_1_bronze()
