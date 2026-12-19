
from pathlib import Path

import pandas as pd
from shapely import wkt


ROAD_FILE = Path("data/silver/openstreetmap/roads.parquet")
STOP_FILE = Path("data/silver/openstreetmap/transport_stops.parquet")


def inspect_dataset(file_path, dataset_name):

    print("\n" + "=" * 60)
    print(f"{dataset_name.upper()} SILVER DATA INSPECTION")
    print("=" * 60)

    df = pd.read_parquet(file_path)

    print(f"Total records: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")

    print("\nMissing values:")
    print(df.isnull().sum())

    geometry_types = {}
    invalid_geometries = 0
    empty_geometries = 0
    null_geometries = 0
    parsing_errors = 0

    min_lon = float("inf")
    min_lat = float("inf")
    max_lon = float("-inf")
    max_lat = float("-inf")

    for value in df["geometry_wkt"]:

        if pd.isna(value):
            null_geometries += 1
            continue

        try:
            geometry = wkt.loads(value)

            if geometry.is_empty:
                empty_geometries += 1
                continue

            geometry_type = geometry.geom_type

            geometry_types[geometry_type] = (
                geometry_types.get(geometry_type, 0) + 1
            )

            if not geometry.is_valid:
                invalid_geometries += 1

            bounds = geometry.bounds

            min_lon = min(min_lon, bounds[0])
            min_lat = min(min_lat, bounds[1])
            max_lon = max(max_lon, bounds[2])
            max_lat = max(max_lat, bounds[3])

        except Exception:
            parsing_errors += 1

    print("\nGeometry inspection:")
    print(f"Geometry types: {geometry_types}")
    print(f"Invalid geometries: {invalid_geometries}")
    print(f"Empty geometries: {empty_geometries}")
    print(f"Null geometries: {null_geometries}")
    print(f"Parsing errors: {parsing_errors}")

    if min_lon != float("inf"):
        print("\nCoordinate bounds:")
        print(f"Minimum longitude: {min_lon}")
        print(f"Minimum latitude: {min_lat}")
        print(f"Maximum longitude: {max_lon}")
        print(f"Maximum latitude: {max_lat}")

        coordinates_valid = (
            min_lon >= -180
            and max_lon <= 180
            and min_lat >= -90
            and max_lat <= 90
        )

        print(
            f"Coordinate range validation: "
            f"{'PASSED' if coordinates_valid else 'FAILED'}"
        )

    print("\n" + "=" * 60)


if __name__ == "__main__":

    inspect_dataset(ROAD_FILE, "Roads")

    inspect_dataset(STOP_FILE, "Transport Stops")
