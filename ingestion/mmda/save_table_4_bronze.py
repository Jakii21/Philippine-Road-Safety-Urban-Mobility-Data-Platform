"""Bronze-layer saver for MMDA AADT Table 4 (by Vehicle Purpose, 2017 and 2023).

Extraction, validation and Bronze CSV/metadata writing live in the shared
`extract_aadt_tables` module (Tables 4-7 share the same overlaid-PDF layout).
"""

from extract_aadt_tables import save_table_bronze

if __name__ == "__main__":
    save_table_bronze(4)
