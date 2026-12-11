import importlib.util
from pathlib import Path

# Load the shared extractor module directly by path (no package install needed).
MODULE_PATH = Path(__file__).resolve().parent / "extract_aadt_tables.py"
spec = importlib.util.spec_from_file_location("extract_aadt_tables", MODULE_PATH)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def to_number(value):
    value = str(value).replace(",", "").strip()
    if value.startswith("(") and value.endswith(")"):
        value = "-" + value[1:-1]
    return float(value) if "." in value else int(value)


def validate_table_5():
    rows = mod.extract_rows(5)

    print("TABLE 5 VALIDATION (Commonwealth Avenue)")
    print("=" * 50)
    print("Vehicle categories:", len([r for r in rows if r[0] != "Total"]))
    print("Total rows:", len([r for r in rows if r[0] == "Total"]))

    expected_order = ["Car", "PUJ", "PUB", "Truck", "Trailer", "Motorcycles", "Tricycles", "Total"]
    names = [r[0] for r in rows]
    assert names == expected_order, f"Unexpected row order/names: {names}"
    print("Row structure and order: PASSED")

    categories = [r for r in rows if r[0] != "Total"]
    total = next(r for r in rows if r[0] == "Total")
    assert len(categories) == 7, "Unexpected number of vehicle categories."

    # Growth volume and percentage checks per row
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
        if round(calc_pct, 1) == round(ngp, 1):
            pass
        else:
            pct_mismatches.append(name)

    assert len(growth_mismatches) == 0, f"Growth mismatches: {growth_mismatches}"
    print("Growth volume calculations: PASSED")
    assert len(pct_mismatches) == 0, f"Growth percentage mismatches: {pct_mismatches}"
    print("Growth percentage calculations: PASSED")

    # Total equals sum of categories
    for col_idx, label in [(1, "aadt_2013"), (2, "aadt_2023"), (3, "growth_volume")]:
        s = sum(to_number(r[col_idx]) for r in categories)
        t = to_number(total[col_idx])
        assert s == t, f"Total mismatch for {label}: sum(categories)={s} total={t}"
    print("Total calculations: PASSED")

    # Spot-check known values from the rendered report table
    by_name = {r[0]: r for r in rows}
    assert to_number(by_name["Car"][1]) == 167583
    assert to_number(by_name["Motorcycles"][4]) == 416.0
    assert to_number(by_name["Tricycles"][3]) == 1313
    assert to_number(by_name["Total"][2]) == 407988
    assert to_number(by_name["PUB"][2]) == 4088
    print("Known-value spot checks: PASSED")

    print("Table 5 structural validation: PASSED")


if __name__ == "__main__":
    validate_table_5()
