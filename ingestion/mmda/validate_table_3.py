import importlib.util
from pathlib import Path

# Load the extractor from the bronze saver to avoid duplicating logic.
SAVER_PATH = Path(__file__).resolve().parent / "save_table_3_bronze.py"
spec = importlib.util.spec_from_file_location("save_table_3_bronze", SAVER_PATH)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def to_number(value):
    value = str(value).replace(",", "").strip()
    if value.startswith("(") and value.endswith(")"):
        value = "-" + value[1:-1]
    return float(value) if "." in value else int(value)


def validate_table_3():
    rows = mod.extract_table_3_rows()

    categories = [r for r in rows if r[0] != "Total"]
    totals = [r for r in rows if r[0] == "Total"]

    print("TABLE 3 VALIDATION")
    print("=" * 50)
    print("Vehicle categories:", len(categories))
    print("Total rows:", len(totals))

    assert len(categories) == 7, "Unexpected number of vehicle categories."
    assert len(totals) == 1, "Total row missing or duplicated."

    # Growth volume and percentage checks
    growth_mismatches = []
    pct_mismatches = []
    for row in rows:
        name, a13, a23, gv, gp = row
        n13 = to_number(a13)
        n23 = to_number(a23)
        ngv = to_number(gv)
        ngp = float(gp)
        if (n23 - n13) != ngv:
            growth_mismatches.append(name)
        calc_pct = ((n23 - n13) / n13) * 100
        if round(calc_pct, 1) != round(ngp, 1):
            pct_mismatches.append(name)

    assert len(growth_mismatches) == 0, f"Growth mismatches: {growth_mismatches}"
    print("Growth volume calculations: PASSED")
    assert len(pct_mismatches) == 0, f"Growth percentage mismatches: {pct_mismatches}"
    print("Growth percentage calculations: PASSED")

    # Total checks
    total = totals[0]
    for col_idx, label in [(1, "aadt_2013"), (2, "aadt_2023"), (3, "growth_volume")]:
        s = sum(to_number(r[col_idx]) for r in categories)
        t = to_number(total[col_idx])
        assert s == t, f"Total mismatch for {label}: sum(categories)={s} total={t}"
    assert to_number(total[2]) - to_number(total[1]) == to_number(total[3])
    print("Total calculations: PASSED")

    # Spot-check known values from report
    by_name = {r[0]: r for r in rows}
    assert by_name["Car"][1] == "1739180"
    assert by_name["Motorcycles"][2] == "1674646"
    assert by_name["Total"][3] == "1099155"
    print("Known-value spot checks: PASSED")

    print("Table 3 structural validation: PASSED")


if __name__ == "__main__":
    validate_table_3()
