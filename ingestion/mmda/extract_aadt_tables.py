"""Shared extraction logic for MMDA AADT Tables 4-7 (page 2 of the report).

The PDF renders Tables 4-7 with heavily overlaid text layers, so pdfplumber's
table extractors return garbled interleaved output. We reconstruct each table
from Calibri word tokens inside a fixed crop region, then resolve the overlaid
duplicates by validating per-row growth math plus the table's category-sum
constraints (no values are ever estimated - only values present in the PDF
that pass all checks are written to Bronze).
"""

import csv
import itertools
import json
import re
from datetime import datetime
from pathlib import Path

import pdfplumber

PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "bronze" / "mmda"
SOURCE_URL = (
    "https://cpbrd.congress.gov.ph/wp-content/uploads/2024/10/"
    "FF2024-38-Metro-Manila-Annual-Average-Daily-Traffic.pdf"
)
REPORT_TITLE = "Metropolitan Manila Annual Average Daily Traffic Statistics: 2013-2023"

NUMBER_RE = re.compile(r"\(?-?[\d,]+(?:\.\d+)?\)?")
YEAR_TOKENS = {"2013", "2017", "2023"}
ROW_TOLERANCE = 2.0

TABLE_CONFIGS = {
    4: {
        "table_description": "AADT by Vehicle Purpose, 2017 and 2023",
        "table_title": "Table 4. Annual Average Daily Traffic by Vehicle Purpose, 2017 and 2023",
        "source_page": 2,
        "region": (25, 600, 285, 775),
        "col_bounds": [(0, 110), (110, 168), (168, 215), (215, 250), (250, 300)],
        "base_year": 2017,
        "label_column": "vehicle_purpose",
        "row_order": ["Total", "Private", "Public", "PUJ", "UV", "Taxi", "PUB", "Tricycles"],
        "sum_groups": [
            (["Private", "Public"], "Total"),
            (["PUJ", "UV", "Taxi", "PUB", "Tricycles"], "Public"),
        ],
    },
    5: {
        "table_description": "AADT in Commonwealth Avenue by Vehicle Type, 2013 and 2023",
        "table_title": (
            "Table 5. Annual Average Daily Traffic in Commonwealth Avenue "
            "by Vehicle Type, 2013 and 2023"
        ),
        "source_page": 2,
        "region": (300, 172, 595, 330),
        "col_bounds": [(300, 374), (374, 420), (420, 470), (470, 525), (525, 595)],
        "base_year": 2013,
        "label_column": "vehicle_type",
        "row_order": ["Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles", "Total"],
        "sum_groups": [
            (["Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles"], "Total")
        ],
    },
    6: {
        "table_description": "AADT in EDSA by Vehicle Type, 2013 and 2023",
        "table_title": "Table 6. Annual Average Daily Traffic in EDSA by Vehicle Type, 2013 and 2023",
        "source_page": 2,
        "region": (300, 394, 595, 545),
        "col_bounds": [(300, 374), (374, 420), (420, 470), (470, 525), (525, 595)],
        "base_year": 2013,
        "label_column": "vehicle_type",
        "row_order": ["Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles", "Total"],
        "sum_groups": [
            (["Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles"], "Total")
        ],
    },
    7: {
        "table_description": "AADT in Quezon Avenue by Vehicle Type, 2013 and 2023",
        "table_title": (
            "Table 7. Annual Average Daily Traffic in Quezon Avenue "
            "by Vehicle Type, 2013 and 2023"
        ),
        "source_page": 2,
        "region": (300, 655, 595, 835),
        "col_bounds": [(300, 374), (374, 420), (420, 470), (470, 525), (525, 595)],
        "base_year": 2013,
        "label_column": "vehicle_type",
        "row_order": ["Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles", "Total"],
        "sum_groups": [
            (["Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles"], "Total")
        ],
    },
}


def _to_float(token: str) -> float:
    t = token.replace(",", "").replace(" ", "").replace("%", "")
    if t.startswith("(") and t.endswith(")"):
        t = "-" + t[1:-1]
    return float(t)


def _normalize(token: str) -> str:
    t = token.replace(",", "").strip()
    if t.startswith("(") and t.endswith(")"):
        t = "-" + t[1:-1]
    return t


def _load_records(cfg):
    """Group Calibri words in the table's crop region into row records."""
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"PDF file not found: {PDF_PATH}")

    with pdfplumber.open(PDF_PATH) as pdf:
        if len(pdf.pages) < cfg["source_page"]:
            raise ValueError(
                f"Expected at least {cfg['source_page']} pages, found {len(pdf.pages)}."
            )
        page = pdf.pages[cfg["source_page"] - 1]
        crop = page.crop(cfg["region"])
        words = crop.extract_words(
            x_tolerance=2, y_tolerance=3, keep_blank_chars=False, extra_attrs=["fontname"]
        )

    calibri = [w for w in words if "Calibri" in (w.get("fontname") or "")]
    groups = []
    for w in sorted(calibri, key=lambda x: (x["top"], x["x0"])):
        placed = False
        for g in groups:
            if abs(g["top"] - w["top"]) <= ROW_TOLERANCE:
                g["words"].append(w)
                g["top"] = min(g["top"], w["top"])
                placed = True
                break
        if not placed:
            groups.append({"top": w["top"], "words": [w]})

    name_hi = cfg["col_bounds"][0][1]
    wanted = cfg["row_order"]
    records = []
    for g in sorted(groups, key=lambda x: x["top"]):
        g["words"].sort(key=lambda x: x["x0"])
        name_tokens = []
        col_tokens = [[] for _ in range(4)]
        for w in g["words"]:
            text = w["text"].strip()
            if w["x0"] < name_hi:
                name_tokens.append({"text": text, "x": w["x0"], "top": w["top"]})
                continue
            for i in range(1, len(cfg["col_bounds"])):
                lo, hi = cfg["col_bounds"][i]
                if lo <= w["x0"] < hi:
                    for m in NUMBER_RE.finditer(text):
                        col_tokens[i - 1].append({"text": m.group(), "x": w["x0"], "top": w["top"]})
                    break

        raw_name = " ".join(t["text"] for t in name_tokens)
        labels = []
        seen = set()
        for t in name_tokens:  # x-order defines the rank used as tie-breaker
            for lab in wanted:
                if lab in seen:
                    continue
                if re.search(rf"\b{re.escape(lab)}\b", t["text"]):
                    labels.append((lab, t["top"]))
                    seen.add(lab)
                    break

        ncols = []
        for toks in col_tokens:
            dedup = []
            for t in toks:
                if not dedup or dedup[-1]["text"] != t["text"]:
                    dedup.append(t)
            if len(dedup) > 1:
                kept = [t for t in dedup if t["text"] not in YEAR_TOKENS]
                dedup = kept or dedup
            ncols.append(dedup)

        records.append({"top": g["top"], "raw": raw_name, "labels": labels, "cols": ncols})
    return records


def _row_candidates(record):
    """Yield validated (label, value-set) candidates found in one row.

    Every candidate must satisfy growth math: value_2023 - value_base ==
    growth_volume and growth_percentage == round(growth * 100, 1).
    Evidence (bonus/topdiff/rankdiff) is used later to break ties between
    equally sum-valid global assignments.
    """
    labels = record["labels"]
    k = len(labels)
    if k == 0:
        return []
    cols = record["cols"]
    raw = record["raw"]
    out = []

    def _pct_match(c4, pct):
        for t in c4:
            try:
                fv = _to_float(t["text"])
            except ValueError:
                continue
            if abs(fv - pct) <= 0.05:
                return t
        return None

    if k == 1:
        lab, ltop = labels[0]
        c1, c2, c3, c4 = cols
        if not (c1 and c2 and c3 and c4):
            return []
        bonus = 2 if raw == lab else 1
        for a in c1:
            for b in c2:
                for g in c3:
                    try:
                        n13 = _to_float(a["text"])
                        n23 = _to_float(b["text"])
                        gv = _to_float(g["text"])
                    except ValueError:
                        continue
                    if n13 == 0 or abs((n23 - n13) - gv) > 0.01:
                        continue
                    pct = round((n23 - n13) / n13 * 100, 1)
                    match = _pct_match(c4, pct)
                    if match is None:
                        continue
                    topdiff = abs(
                        (a["top"] + b["top"] + g["top"] + match["top"]) / 4.0 - ltop
                    )
                    out.append(
                        {
                            "label": lab,
                            "values": [a["text"], b["text"], g["text"], match["text"]],
                            "bonus": bonus,
                            "topdiff": topdiff,
                            "rankdiff": 0.0,
                            "top": record["top"],
                            "raw": raw,
                        }
                    )
        return out

    # k > 1: one overlaid row per label; value-sets are index-aligned across
    # the numeric columns, and each set is offered to every label in the row.
    if not (len(cols[0]) == len(cols[1]) == len(cols[2]) == k and len(cols[3]) >= k):
        return []
    for i in range(k):
        a, b, g = cols[0][i], cols[1][i], cols[2][i]
        try:
            n13 = _to_float(a["text"])
            n23 = _to_float(b["text"])
            gv = _to_float(g["text"])
        except ValueError:
            continue
        if n13 == 0 or abs((n23 - n13) - gv) > 0.01:
            continue
        pct = round((n23 - n13) / n13 * 100, 1)
        match = _pct_match(cols[3], pct)
        if match is None:
            continue
        set_top = (a["top"] + b["top"] + g["top"] + match["top"]) / 4.0
        for rank, (lab, ltop) in enumerate(labels):
            out.append(
                {
                    "label": lab,
                    "values": [a["text"], b["text"], g["text"], match["text"]],
                    "bonus": 0,
                    "topdiff": abs(set_top - ltop),
                    "rankdiff": float(abs(rank - i)),
                    "top": record["top"],
                    "raw": raw,
                }
            )
    return out


def _collect_candidates(records):
    """Per label: validated candidates, deduplicated by normalized values."""
    cands = {}
    for rec in records:
        for cand in _row_candidates(rec):
            cands.setdefault(cand["label"], []).append(cand)
    for lab, lst in cands.items():
        best = {}
        for c in lst:
            key = tuple(_normalize(v) for v in c["values"])
            rank_key = (c["bonus"], -c["topdiff"], -c["rankdiff"])
            if key not in best or rank_key > best[key][0]:
                best[key] = (rank_key, c)
        cands[lab] = [c for _, c in best.values()]
    return cands


def _sums_ok(assignment, cfg):
    for members, target in cfg["sum_groups"]:
        try:
            tvals = [_to_float(assignment[target]["values"][i]) for i in range(3)]
        except (KeyError, IndexError):
            return False
        svals = [0.0, 0.0, 0.0]
        for m in members:
            if m not in assignment:
                return False
            for i in range(3):
                svals[i] += _to_float(assignment[m]["values"][i])
        if any(abs(svals[i] - tvals[i]) > 0.01 for i in range(3)):
            return False
    return True


def _solve(cfg, cands):
    """Pick one candidate per row label, maximizing evidence among
    assignments that satisfy the table's category-sum constraints."""
    labels = cfg["row_order"]
    missing = [l for l in labels if not cands.get(l)]
    if missing:
        raise ValueError(
            f"{cfg['table_title']}: no validated candidates for {missing}."
        )
    best = None
    for combo in itertools.product(*[cands[l] for l in labels]):
        assignment = dict(zip(labels, combo))
        if not _sums_ok(assignment, cfg):
            continue
        score = (
            sum(c["bonus"] for c in combo),
            -sum(c["topdiff"] for c in combo),
            -sum(c["rankdiff"] for c in combo),
        )
        if best is None or score > best[0]:
            best = (score, assignment)
    if best is None:
        raise ValueError(
            f"{cfg['table_title']}: no candidate assignment satisfies sum constraints "
            f"{cfg['sum_groups']}."
        )
    return best[1]


def extract_rows(table_number: int):
    """Return rows [[label, base, y2023, growth_volume, growth_pct], ...]."""
    cfg = TABLE_CONFIGS[table_number]
    records = _load_records(cfg)
    cands = _collect_candidates(records)
    assignment = _solve(cfg, cands)
    rows = []
    for lab in cfg["row_order"]:
        vals = [_normalize(v) for v in assignment[lab]["values"]]
        rows.append([lab] + vals)
    return rows


def validate_rows(table_number: int, rows):
    """Assert growth math and category-sum constraints hold for extracted rows."""
    cfg = TABLE_CONFIGS[table_number]
    names = [r[0] for r in rows]
    assert names == cfg["row_order"], f"Unexpected row order/names: {names}"

    for row in rows:
        name, base, y23, gv, gp = row
        n_base = _to_float(base)
        n_23 = _to_float(y23)
        n_gv = _to_float(gv)
        n_gp = float(gp)
        assert abs((n_23 - n_base) - n_gv) < 0.01, f"Growth mismatch for {name}"
        calc = ((n_23 - n_base) / n_base) * 100
        assert round(calc, 1) == round(n_gp, 1), f"Pct mismatch for {name}: {calc} vs {n_gp}"

    by_name = {r[0]: r for r in rows}
    for members, target in cfg["sum_groups"]:
        for col_idx, col_label in [(1, "base"), (2, "y2023"), (3, "growth_volume")]:
            s = sum(_to_float(by_name[m][col_idx]) for m in members)
            t = _to_float(by_name[target][col_idx])
            assert abs(s - t) < 0.01, (
                f"Sum mismatch for {col_label}: sum({'+'.join(members)})={s} {target}={t}"
            )


def save_table_bronze(table_number: int):
    cfg = TABLE_CONFIGS[table_number]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = extract_rows(table_number)
    validate_rows(table_number, rows)

    columns = [
        cfg["label_column"],
        f"aadt_{cfg['base_year']}",
        "aadt_2023",
        "growth_volume",
        "growth_percentage",
    ]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = OUTPUT_DIR / f"table_{table_number}_aadt_{timestamp}.csv"
    metadata_path = OUTPUT_DIR / f"table_{table_number}_metadata_{timestamp}.json"

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        writer.writerows(rows)

    sum_desc = "; ".join(
        f"sum({'+'.join(m)}) == {t}" for m, t in cfg["sum_groups"]
    )
    metadata = {
        "source_name": "MMDA AADT Report",
        "source_url": SOURCE_URL,
        "source_file": PDF_PATH.name,
        "report_title": REPORT_TITLE,
        "table_number": table_number,
        "table_description": cfg["table_description"],
        "table_title": cfg["table_title"],
        "source_page": cfg["source_page"],
        "extracted_at": datetime.now().isoformat(),
        "extracted_records": len(rows),
        "columns": columns,
        "extraction_method": (
            "pdfplumber word-token reconstruction (Calibri font, Table "
            f"{table_number} crop region) with growth-math and category-sum validation"
        ),
        "data_layer": "Bronze",
        "notes": (
            "pdfplumber table extractors garble this table's overlaid PDF text "
            "layers; rows reconstructed from Calibri word tokens within the table "
            f"crop region. Validated before writing: per-row growth math; {sum_desc}. "
            "All values are transcribed from the source PDF - none estimated."
        ),
    }

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print(f"TABLE {table_number} BRONZE EXTRACTION")
    print("=" * 50)
    print("CSV saved:", csv_path)
    print("Metadata saved:", metadata_path)
    print("Extracted rows:", len(rows))
    print("Validation: PASSED")
    print("Extraction completed.")
