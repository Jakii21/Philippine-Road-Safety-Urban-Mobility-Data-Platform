
import pdfplumber

from pathlib import Path


PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)

# Table 3 is the left-hand table on page 2. Keep the diagnostic crop
# restricted to that table so the adjacent narrative and Table 5-7 content
# are not mixed into the extracted words.
PAGE_NUMBER = 2
TABLE_REGION = (30, 305, 285, 400)
ROW_TOLERANCE = 3


def group_words_by_row(words):
    """Group PDF words that share approximately the same visual row."""

    rows = []

    for word in sorted(words, key=lambda item: (item["top"], item["x0"])):
        matching_row = None

        for row in rows:
            if abs(row["top"] - word["top"]) <= ROW_TOLERANCE:
                matching_row = row
                break

        if matching_row is None:
            rows.append(
                {
                    "top": word["top"],
                    "words": [word]
                }
            )
        else:
            matching_row["words"].append(word)
            matching_row["top"] = min(
                matching_row["top"],
                word["top"]
            )

    for row in rows:
        row["words"].sort(key=lambda item: item["x0"])
        row["text"] = " ".join(
            word["text"] for word in row["words"]
        )

    return sorted(rows, key=lambda row: row["top"])


def inspect_table_3_words():
    """Inspect Table 3 text tokens grouped by their visual PDF rows."""

    if not PDF_PATH.exists():
        raise FileNotFoundError(f"PDF file not found: {PDF_PATH}")

    with pdfplumber.open(PDF_PATH) as pdf:
        if len(pdf.pages) < PAGE_NUMBER:
            raise ValueError(
                f"Expected at least {PAGE_NUMBER} pages, found {len(pdf.pages)}."
            )

        page = pdf.pages[PAGE_NUMBER - 1]
        table_region = page.crop(TABLE_REGION)
        words = table_region.extract_words(
            x_tolerance=2,
            y_tolerance=3,
            keep_blank_chars=False
        )

    rows = group_words_by_row(words)

    print("TABLE 3 WORD-ROW DIAGNOSTIC")
    print("=" * 70)
    print("Page:", PAGE_NUMBER)
    print("Crop:", TABLE_REGION)
    print("Word tokens:", len(words))
    print("Visual rows:", len(rows))
    print()

    for index, row in enumerate(rows, start=1):
        print(
            f"Row {index:02d} | top={row['top']:.2f} | "
            f"{row['text']}"
        )


if __name__ == "__main__":
    inspect_table_3_words()
