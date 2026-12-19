
from pathlib import Path
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ROAD_FILE = (
    PROJECT_ROOT
    / "data"
    / "silver"
    / "openstreetmap"
    / "roads.parquet"
)

STOP_FILE = (
    PROJECT_ROOT
    / "data"
    / "silver"
    / "openstreetmap"
    / "transport_stops.parquet"
)

BATCH_SIZE = 5000


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

load_dotenv(PROJECT_ROOT / ".env")

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=int(os.getenv("POSTGRES_PORT", "5432")),
    database=os.getenv("POSTGRES_DB"),
)

engine = create_engine(database_url)


# --------------------------------------------------
# VALUE CLEANING
# --------------------------------------------------

def clean_value(value):
    """Turn pandas NaN/NA into SQL NULL; pass real values through."""

    if pd.isna(value):
        return None

    return value


def clean_lanes(value):
    """Silver lanes is float64 with NaN; Gold is a nullable integer."""

    if pd.isna(value):
        return None

    return int(value)


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

def validate_dataset(df, dataset_name, expected_columns):

    print(f"\nValidating {dataset_name}...")

    missing_columns = [
        column
        for column in expected_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in {dataset_name}: {missing_columns}"
        )

    if df.empty:
        raise ValueError(
            f"{dataset_name} contains no records."
        )

    if df["osm_id"].isnull().any():
        raise ValueError(
            f"Null OSM IDs detected in {dataset_name}."
        )

    if df["osm_id"].duplicated().any():
        raise ValueError(
            f"Duplicate OSM IDs detected in {dataset_name}."
        )

    if df["geometry_wkt"].isnull().any():
        raise ValueError(
            f"Null geometries detected in {dataset_name}."
        )

    print(f"{dataset_name} validation: PASSED")


# --------------------------------------------------
# LOAD ROADS
# --------------------------------------------------

def load_roads(connection, df):

    print("\nLoading road segments...")

    connection.execute(
        text("DELETE FROM gold.dim_road_segment")
    )

    insert_sql = text("""
        INSERT INTO gold.dim_road_segment (
            osm_id,
            highway,
            name,
            ref,
            lanes,
            oneway,
            surface,
            maxspeed,
            geom
        )
        VALUES (
            :osm_id,
            :highway,
            :name,
            :ref,
            :lanes,
            :oneway,
            :surface,
            :maxspeed,
            ST_GeomFromText(:geometry_wkt, 4326)
        )
    """)

    columns = [
        "osm_id",
        "highway",
        "name",
        "ref",
        "lanes",
        "oneway",
        "surface",
        "maxspeed",
        "geometry_wkt",
    ]

    records = [
        {
            "osm_id": int(row["osm_id"]),
            "highway": clean_value(row["highway"]),
            "name": clean_value(row["name"]),
            "ref": clean_value(row["ref"]),
            "lanes": clean_lanes(row["lanes"]),
            "oneway": clean_value(row["oneway"]),
            "surface": clean_value(row["surface"]),
            "maxspeed": clean_value(row["maxspeed"]),
            "geometry_wkt": row["geometry_wkt"],
        }
        for row in df[columns].to_dict(orient="records")
    ]

    for start in range(0, len(records), BATCH_SIZE):

        batch = records[start:start + BATCH_SIZE]

        connection.execute(insert_sql, batch)

        print(
            f"Road records loaded: "
            f"{min(start + BATCH_SIZE, len(records)):,}"
            f"/{len(records):,}"
        )

    print("Road segment loading completed.")


# --------------------------------------------------
# LOAD TRANSPORT STOPS
# --------------------------------------------------

def load_transport_stops(connection, df):

    print("\nLoading transport stops...")

    connection.execute(
        text("DELETE FROM gold.dim_transport_stop")
    )

    insert_sql = text("""
        INSERT INTO gold.dim_transport_stop (
            osm_id,
            stop_kind,
            public_transport,
            name,
            geom
        )
        VALUES (
            :osm_id,
            :stop_kind,
            :public_transport,
            :name,
            ST_GeomFromText(:geometry_wkt, 4326)
        )
    """)

    columns = [
        "osm_id",
        "stop_kind",
        "public_transport",
        "name",
        "geometry_wkt",
    ]

    records = [
        {
            "osm_id": int(row["osm_id"]),
            "stop_kind": clean_value(row["stop_kind"]),
            "public_transport": clean_value(row["public_transport"]),
            "name": clean_value(row["name"]),
            "geometry_wkt": row["geometry_wkt"],
        }
        for row in df[columns].to_dict(orient="records")
    ]

    for start in range(0, len(records), BATCH_SIZE):

        batch = records[start:start + BATCH_SIZE]

        connection.execute(insert_sql, batch)

        print(
            f"Transport stops loaded: "
            f"{min(start + BATCH_SIZE, len(records)):,}"
            f"/{len(records):,}"
        )

    print("Transport stop loading completed.")


# --------------------------------------------------
# VERIFY GOLD TABLES
# --------------------------------------------------

def verify_gold_tables(connection, expected_roads, expected_stops):

    print("\nVerifying Gold tables...")

    road_count = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM gold.dim_road_segment
        """)
    ).scalar_one()

    stop_count = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM gold.dim_transport_stop
        """)
    ).scalar_one()

    print(f"Road segments in Gold: {road_count:,}")
    print(f"Transport stops in Gold: {stop_count:,}")

    if road_count != expected_roads:
        raise ValueError(
            f"Road count mismatch. Expected {expected_roads}, "
            f"found {road_count}."
        )

    if stop_count != expected_stops:
        raise ValueError(
            f"Transport stop count mismatch. Expected {expected_stops}, "
            f"found {stop_count}."
        )

    geometry_results = connection.execute(
        text("""
            SELECT
                'dim_road_segment' AS table_name,
                ST_SRID(geom) AS srid,
                GeometryType(geom) AS geometry_type,
                COUNT(*) AS records
            FROM gold.dim_road_segment
            GROUP BY ST_SRID(geom), GeometryType(geom)

            UNION ALL

            SELECT
                'dim_transport_stop',
                ST_SRID(geom),
                GeometryType(geom),
                COUNT(*)
            FROM gold.dim_transport_stop
            GROUP BY ST_SRID(geom), GeometryType(geom)

            ORDER BY table_name
        """)
    ).fetchall()

    print("\nPostGIS geometry verification:")

    for row in geometry_results:
        print(row)

    print("\nGold table verification: PASSED")


# --------------------------------------------------
# MAIN PIPELINE
# --------------------------------------------------

def main():

    print("=" * 55)
    print("OSM SILVER-TO-GOLD LOADING PIPELINE")
    print("=" * 55)

    try:

        print("\nConnecting to PostgreSQL...")

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("PostgreSQL connection: SUCCESS")

        # Read Silver datasets
        print("\nReading OSM Silver datasets...")

        roads_df = pd.read_parquet(ROAD_FILE)
        stops_df = pd.read_parquet(STOP_FILE)

        print(f"Road records extracted: {len(roads_df):,}")
        print(f"Transport stops extracted: {len(stops_df):,}")

        # Validate before modifying Gold tables
        validate_dataset(
            roads_df,
            "Road dataset",
            [
                "osm_id",
                "highway",
                "name",
                "ref",
                "lanes",
                "oneway",
                "surface",
                "maxspeed",
                "geometry_wkt",
            ],
        )

        validate_dataset(
            stops_df,
            "Transport stop dataset",
            [
                "osm_id",
                "stop_kind",
                "public_transport",
                "name",
                "geometry_wkt",
            ],
        )

        # Both Gold loads run in one transaction.
        # If either load fails, both changes are rolled back.
        print("\nStarting Gold loading transaction...")

        with engine.begin() as connection:

            load_roads(connection, roads_df)

            load_transport_stops(connection, stops_df)

            verify_gold_tables(
                connection,
                len(roads_df),
                len(stops_df),
            )

        print("\n" + "=" * 55)
        print("OSM LOADING PIPELINE COMPLETED")
        print("=" * 55)

    except Exception as error:

        print("\n" + "=" * 55)
        print("PIPELINE FAILED")
        print(f"Error: {error}")
        print("=" * 55)

        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
