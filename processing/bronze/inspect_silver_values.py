
from pathlib import Path
import pandas as pd

SILVER_PATH = Path("data/silver")


def inspect_silver_values():

    datasets = [
        "psa/psa_road_crashes.parquet",
        "mmda/mmda_aadt_observations.parquet",
        "openstreetmap/roads.parquet",
        "openstreetmap/transport_stops.parquet"
    ]

    for dataset in datasets:

        file_path = SILVER_PATH / dataset

        df = pd.read_parquet(file_path)

        print("\n" + "=" * 80)
        print("DATASET:", dataset)
        print("=" * 80)

        print("Rows:", len(df))

        if "source_table" in df.columns:
            print("\nSource table distribution:")
            print(df["source_table"].value_counts(dropna=False))

        if "record_type" in df.columns:
            print("\nRecord type distribution:")
            print(df["record_type"].value_counts(dropna=False))

        if "is_total" in df.columns:
            print("\nTotal record distribution:")
            print(df["is_total"].value_counts(dropna=False))

        if "year" in df.columns:
            print("\nYear distribution:")
            print(df["year"].value_counts(dropna=False).sort_index())

        if "highway" in df.columns:
            print("\nHighway types:")
            print(df["highway"].value_counts(dropna=False).head(20))

        if "stop_kind" in df.columns:
            print("\nTransport stop types:")
            print(df["stop_kind"].value_counts(dropna=False))

        print("\nSample records:")
        print(df.head(5).to_string(index=False))


if __name__ == "__main__":
    inspect_silver_values()
