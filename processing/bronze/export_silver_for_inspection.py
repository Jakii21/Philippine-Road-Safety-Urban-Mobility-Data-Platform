
from pathlib import Path
import pandas as pd

SILVER_PATH = Path("data/silver")
OUTPUT_PATH = Path("data/silver/inspection")

datasets = [
    "psa/psa_road_crashes.parquet",
    "mmda/mmda_aadt_observations.parquet",
    "openstreetmap/roads.parquet",
    "openstreetmap/transport_stops.parquet"
]


def export_silver_datasets():

    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    for dataset in datasets:

        file_path = SILVER_PATH / dataset
        df = pd.read_parquet(file_path)

        output_name = file_path.stem + ".csv"
        output_file = OUTPUT_PATH / output_name

        # Export a limited preview for large datasets.
        if len(df) > 1000:
            preview = df.head(100)
        else:
            preview = df

        preview.to_csv(output_file, index=False)

        print(f"Exported: {output_file}")
        print(f"Total source rows: {len(df)}")
        print(f"Preview rows: {len(preview)}")
        print("-" * 50)


if __name__ == "__main__":
    export_silver_datasets()
