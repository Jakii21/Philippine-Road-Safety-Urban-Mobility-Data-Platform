import pdfplumber
import csv
import json
import re
from pathlib import Path
from datetime import datetime

PDF_PATH = Path(r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf")
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "bronze" / "mmda"
SOURCE_URL = (
    "https://cpbrd.congress.gov.ph/wp-content/uploads/2024/10/"
    "FF2024-38-Metro-Manila-Annual-Average-Daily-Traffic.pdf"
)

# Table 3 is the left-hand table on page 2 of the PDF.
PAGE_NUMBER = 2
TABLE_REGION = (25, 314, 285, 400)
ROW_TOLERANCE = 2.0
WANTED = ["Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles", "Total"]


def parse_num(token: str):
    t = token.replace(",", "").replace(" ", "").replace("%", "")
    if re.fullmatch(r"\(?-?\d+(?:\.\d+)?\)?", t):
        if t.startswith("(") and t.endswith(")"):
            return "-" + t[1:-1]
        return t
    return None


def extract_table_3_rows():
    """Extract Table 3 rows from garbled PDF layout using Calibri word tokens.

    pdfplumber's grid/text table extraction mis-reads this table because the
    PDF renders text as fragmented glyphs. We reconstruct rows from word tokens
    (Calibri font) within the known Table 3 region, then parse numeric columns.
    """
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"PDF file not found: {PDF_PATH}")

    with pdfplumber.open(PDF_PATH) as pdf:
        if len(pdf.pages) < PAGE_NUMBER:
            raise ValueError(f"Expected at least {PAGE_NUMBER} pages, found {len(pdf.pages)}.")
        page = pdf.pages[PAGE_NUMBER - 1]
        crop = page.crop(TABLE_REGION)
        words = crop.extract_words(x_tolerance=2, y_tolerance=3, keep_blank_chars=False, extra_attrs=["fontname"])

    calibri = [w for w in words if "Calibri" in (w.get("fontname") or "")]
    rows = []
    for w in sorted(calibri, key=lambda x: (x["top"], x["x0"])):
        placed = False
        for r in rows:
            if abs(r["top"] - w["top"]) <= ROW_TOLERANCE:
                r["words"].append(w)
                r["top"] = min(r["top"], w["top"])
                placed = True
                break
        if not placed:
            rows.append({"top": w["top"], "words": [w]})

    row_infos = []
    for r in sorted(rows, key=lambda x: x["top"]):
        r["words"].sort(key=lambda x: x["x0"])
        name_parts = []
        num_tokens = []
        for w in r["words"]:
            x = w["x0"]
            t = w["text"].strip()
            if x < 100:
                name_parts.append(t)
            else:
                for m in re.finditer(r"\(?-?[\d,]+(?:\.\d+)?\)?", t):
                    num_tokens.append(m.group())
        raw_name = " ".join(name_parts).strip()
        labels = [lab for lab in WANTED if re.search(rf"\b{re.escape(lab)}\b", raw_name)]
        nums = []
        for tok in num_tokens:
            pn = parse_num(tok)
            if pn is not None:
                nums.append(pn)
        # de-dup consecutive duplicates caused by overlaid glyph runs
        dedup = []
        for n in nums:
            if not dedup or dedup[-1] != n:
                dedup.append(n)
        if len(dedup) == 8 and dedup[0:4] == dedup[4:8]:
            dedup = dedup[:4]
        row_infos.append({"top": r["top"], "raw": raw_name, "labels": labels, "nums": dedup})

    picked = {}
    for lab in WANTED:
        best = None
        best_score = -1
        for info in row_infos:
            if lab not in info["labels"]:
                continue
            score = 0
            if info["raw"] == lab:
                score += 5
            if len(info["labels"]) == 1:
                score += 3
            if len(info["nums"]) == 4:
                score += 3
            if len(info["nums"]) >= 4:
                score += 1
            # penalize garbled names
            clean = info["raw"].replace(" ", "")
            if any(c.isalpha() and c.lower() not in lab.lower() for c in clean):
                score -= 1
            if score > best_score:
                best_score = score
                best = info
        if best is None:
            raise ValueError(f"Could not locate row for vehicle type '{lab}' in Table 3.")
        nums = best["nums"][:4]
        if len(nums) != 4:
            raise ValueError(f"Expected 4 numeric columns for '{lab}', got {nums} (raw: {best['raw']})")
        picked[lab] = nums

    data_rows = []
    for lab in WANTED:
        aadt_2013, aadt_2023, growth_volume, growth_pct = picked[lab]
        data_rows.append([lab, aadt_2013, aadt_2023, growth_volume, growth_pct])
    return data_rows


def to_number(value: str):
    value = value.replace(",", "").strip()
    if value.startswith("(") and value.endswith(")"):
        value = "-" + value[1:-1]
    return float(value) if "." in value else int(value)


def validate_rows(data_rows):
    # 7 vehicle categories + 1 total
    assert len(data_rows) == 8, f"Expected 8 rows (7 types + total), got {len(data_rows)}"
    names = [r[0] for r in data_rows]
    assert names == WANTED, f"Unexpected row order/names: {names}"

    # Validate growth math per row
    for row in data_rows:
        name, a13, a23, gv, gp = row
        n13 = to_number(a13)
        n23 = to_number(a23)
        ngv = to_number(gv)
        ngp = float(gp)
        assert n23 - n13 == ngv, f"Growth mismatch for {name}: {n23}-{n13} != {ngv}"
        calc_pct = ((n23 - n13) / n13) * 100
        assert round(calc_pct, 1) == round(ngp, 1), f"Pct mismatch for {name}: {calc_pct} vs {ngp}"

    # Validate total equals sum of categories
    cats = data_rows[:-1]
    total = data_rows[-1]
    for col_idx, label in [(1, "aadt_2013"), (2, "aadt_2023"), (3, "growth_volume")]:
        s = sum(to_number(r[col_idx]) for r in cats)
        t = to_number(total[col_idx])
        assert s == t, f"Total mismatch for {label}: sum(categories)={s} total={t}"


def save_table_3_bronze():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    data_rows = extract_table_3_rows()
    validate_rows(data_rows)

    columns = [
        "vehicle_type",
        "aadt_2013",
        "aadt_2023",
        "growth_volume",
        "growth_percentage",
    ]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = OUTPUT_DIR / f"table_3_aadt_{timestamp}.csv"
    metadata_path = OUTPUT_DIR / f"table_3_metadata_{timestamp}.json"

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        writer.writerows(data_rows)

    metadata = {
        "source_name": "MMDA AADT Report",
        "source_url": SOURCE_URL,
        "source_file": PDF_PATH.name,
        "report_title": "Metropolitan Manila Annual Average Daily Traffic Statistics: 2013-2023",
        "table_number": 3,
        "table_description": "AADT by Vehicle Type (Overall)",
        "source_page": PAGE_NUMBER,
        "extracted_at": datetime.now().isoformat(),
        "extracted_records": len(data_rows),
        "columns": columns,
        "extraction_method": "pdfplumber word-token reconstruction (Calibri font, Table 3 crop region)",
        "data_layer": "Bronze",
        "notes": "pdfplumber table extractors garble this table's fragmented PDF glyphs; rows reconstructed from Calibri word tokens within the Table 3 region.",
    }

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("TABLE 3 BRONZE EXTRACTION")
    print("=" * 50)
    print("CSV saved:", csv_path)
    print("Metadata saved:", metadata_path)
    print("Extracted rows:", len(data_rows))
    print("Validation: PASSED")
    print("Extraction completed.")


if __name__ == "__main__":
    save_table_3_bronze()
