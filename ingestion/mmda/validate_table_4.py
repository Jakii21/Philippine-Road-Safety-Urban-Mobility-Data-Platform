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


def validate_table_4():
    rows = mod.extract_rows(4)

    print("TABLE 4 VALIDATION")
    print("=" * 50)
    print("Rows:", len(rows))

    expected_order = ["Total", "Private", "Public", "PUJ", "UV", "Taxi", "PUB", "Tricycles"]
    names = [r[0] for r in rows]
    assert names == expected_order, f"Unexpected row order/names: {names}"
    print("Row structure and order: PASSED")

    # Growth volume and percentage checks per row
    growth_mismatches = []
    pct_mismatches = []
    for row in rows:
        name, a17, a23, gv, gp = row
        n17 = to_number(a17)
        n23 = to_number(a23)
        ngv = to_number(gv)
        ngp = float(gp)
        if (n23 - n17) != ngv:
            growth_mismatches.append(name)
        calc_pct = ((n23 - n17) / n17) * 100
        if round(calc_pct, 1) != round(ngp, 1):
            pct_mismatches.append(name)

    assert len(growth_mismatches) == 0, f"Growth mismatches: {growth_mismatches}"
    print("Growth volume calculations: PASSED")
    assert len(pct_mismatches) == 0, f"Growth percentage mismatches: {pct_mismatches}"
    print("Growth percentage calculations: PASSED")

    by_name = {r[0]: r for r in rows}

    # Hierarchy: Total = Private + Public; Public = PUJ + UV + Taxi + PUB + Tricycles
    for col_idx, label in [(1, "aadt_2017"), (2, "aadt_2023"), (3, "growth_volume")]:
        s = to_number(by_name["Private"][col_idx]) + to_number(by_name["Public"][col_idx])
        t = to_number(by_name["Total"][col_idx])
        assert s == t, f"Total mismatch for {label}: Private+Public={s} Total={t}"
    print("Private + Public = Total: PASSED")

    subtypes = ["PUJ", "UV", "Taxi", "PUB", "Tricycles"]
    for col_idx, label in [(1, "aadt_2017"), (2, "aadt_2023"), (3, "growth_volume")]:
        s = sum(to_number(by_name[m][col_idx]) for m in subtypes)
        t = to_number(by_name["Public"][col_idx])
        assert s == t, f"Public mismatch for {label}: subtypes={s} Public={t}"
    print("PUJ + UV + Taxi + PUB + Tricycles = Public: PASSED")

    # Spot-check known values from the rendered report table
    assert to_number(by_name["Total"][1]) == 2699051
    assert to_number(by_name["Private"][2]) == 3349502
    assert to_number(by_name["Public"][3]) == -134196
    assert to_number(by_name["UV"][4]) == -68.8
    assert to_number(by_name["Tricycles"][2]) == 33397
    assert to_number(by_name["PUB"][1]) == 32647
    print("Known-value spot checks: PASSED")

    print("Table 4 structural validation: PASSED")


if __name__ == "__main__":
    validate_table_4()
