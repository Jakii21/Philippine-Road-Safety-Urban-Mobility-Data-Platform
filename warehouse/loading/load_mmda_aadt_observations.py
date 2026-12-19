
from pathlib import Path
import os
import sys

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# =========================================================
# 1. PROJECT CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_FILE = (
    PROJECT_ROOT
    / "data"
    / "silver"
    / "mmda"
    / "mmda_aadt_observations.parquet"
)

load_dotenv(PROJECT_ROOT / ".env")


# =========================================================
# 2. DATABASE CONNECTION
# =========================================================

def create_database_engine():

    required_variables = [
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD"
    ]

    missing = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:
        raise ValueError(
            f"Missing environment variables: {missing}"
        )

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.getenv("POSTGRES_DB")
    )

    return create_engine(database_url)


# =========================================================
# 3. EXTRACT SILVER DATA
# =========================================================

def extract_data():

    print("Reading MMDA Silver dataset...")

    if not SILVER_FILE.exists():
        raise FileNotFoundError(
            f"Silver file not found: {SILVER_FILE}"
        )

    df = pd.read_parquet(SILVER_FILE)

    print(f"Records extracted: {len(df)}")

    return df


# =========================================================
# 4. VALIDATE DATA
# =========================================================

def validate_data(df):

    print("\nValidating MMDA records...")

    required_columns = [
        "source_table",
        "table_description",
        "source_row",
        "record_type",
        "section",
        "category",
        "is_total",
        "road_class",
        "thoroughfare",
        "vehicle_type",
        "vehicle_purpose",
        "baseline_year",
        "aadt_baseline",
        "aadt_2023",
        "growth_volume",
        "growth_percentage",
        "source_file"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError("MMDA dataset is empty.")

    if df["source_table"].isnull().any():
        raise ValueError("Missing source table numbers.")

    if not df["source_table"].between(1, 7).all():
        raise ValueError("Invalid source table number.")

    if df["baseline_year"].isnull().any():
        raise ValueError("Missing baseline years.")

    if df["aadt_baseline"].isnull().any():
        raise ValueError("Missing baseline AADT values.")

    if df["aadt_2023"].isnull().any():
        raise ValueError("Missing 2023 AADT values.")

    # AADT traffic volumes cannot be negative.
# Growth volume can be negative because traffic may decline.

    aadt_columns = [
        "aadt_baseline",
        "aadt_2023"
    ]

    for column in aadt_columns:

        if (df[column] < 0).any():

            raise ValueError(
                f"Negative AADT values detected in {column}."
            )

    # Check the growth-volume calculations.
    expected_growth = (
        df["aadt_2023"] - df["aadt_baseline"]
    )

    if not expected_growth.equals(df["growth_volume"]):
        raise ValueError(
            "Growth volume calculations do not match."
        )

    print("MMDA validation: PASSED")

    return df


# =========================================================
# 5. TRANSFORM DATA
# =========================================================

def clean_value(value):

    if pd.isna(value):
        return None

    return value


def transform_data(df):

    print("\nPreparing MMDA records for Gold...")

    records = []

    for row in df.to_dict(orient="records"):

        records.append({

            "source_table": int(row["source_table"]),

            "table_description": str(
                row["table_description"]
            ),

            "source_row": clean_value(row["source_row"]),

            "record_type": clean_value(row["record_type"]),

            "section": clean_value(row["section"]),

            "category": clean_value(row["category"]),

            "is_total": bool(row["is_total"]),

            "road_class": clean_value(row["road_class"]),

            "thoroughfare": clean_value(row["thoroughfare"]),

            "vehicle_type": clean_value(row["vehicle_type"]),

            "vehicle_purpose": clean_value(row["vehicle_purpose"]),

            "baseline_year": int(row["baseline_year"]),

            "comparison_year": 2023,

            "aadt_baseline": int(row["aadt_baseline"]),

            "aadt_comparison": int(row["aadt_2023"]),

            "growth_volume": int(row["growth_volume"]),

            "growth_percentage": clean_value(
                row["growth_percentage"]
            ),

            "source_file": str(row["source_file"])

        })

    print(f"Records prepared: {len(records)}")

    return records


# =========================================================
# 6. LOAD DATA INTO GOLD
# =========================================================

def load_data(engine, records):

    print("\nLoading records into PostgreSQL...")

    insert_query = text("""
        INSERT INTO gold.fact_aadt_observations (

            source_table,
            table_description,
            source_row,
            record_type,
            section,
            category,
            is_total,
            road_class,
            thoroughfare,
            vehicle_type,
            vehicle_purpose,
            baseline_year,
            comparison_year,
            aadt_baseline,
            aadt_comparison,
            growth_volume,
            growth_percentage,
            source_file

        )
        VALUES (

            :source_table,
            :table_description,
            :source_row,
            :record_type,
            :section,
            :category,
            :is_total,
            :road_class,
            :thoroughfare,
            :vehicle_type,
            :vehicle_purpose,
            :baseline_year,
            :comparison_year,
            :aadt_baseline,
            :aadt_comparison,
            :growth_volume,
            :growth_percentage,
            :source_file

        );
    """)

    # Full replacement is performed inside one transaction.
    # If insertion fails, the previous records are restored.

    with engine.begin() as connection:

        connection.execute(
            text("""
                DELETE FROM gold.fact_aadt_observations;
            """)
        )

        connection.execute(
            insert_query,
            records
        )

    print(f"Records loaded successfully: {len(records)}")


# =========================================================
# 7. VERIFY DATABASE RECORDS
# =========================================================

def verify_data(engine):

    print("\nVerifying Gold table...")

    query = text("""
        SELECT
            source_table,
            record_type,
            COUNT(*) AS record_count
        FROM gold.fact_aadt_observations
        GROUP BY source_table, record_type
        ORDER BY source_table, record_type;
    """)

    total_query = text("""
        SELECT COUNT(*)
        FROM gold.fact_aadt_observations;
    """)

    with engine.connect() as connection:

        rows = connection.execute(query).fetchall()

        total_records = connection.execute(
            total_query
        ).scalar_one()

    print("\nRecords by source table and record type:")

    for row in rows:
        print(row)

    print(f"\nTotal records currently in Gold: {total_records}")

    if total_records != 79:
        raise ValueError(
            f"Expected 79 records, found {total_records}."
        )

    return total_records


# =========================================================
# 8. MAIN PIPELINE
# =========================================================

def main():

    print("=" * 55)
    print("MMDA SILVER-TO-GOLD LOADING PIPELINE")
    print("=" * 55)

    engine = None

    try:

        engine = create_database_engine()

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("\nPostgreSQL connection: SUCCESS")

        # Extract
        df = extract_data()

        # Validate
        df = validate_data(df)

        # Transform
        records = transform_data(df)

        # Load
        load_data(engine, records)

        # Verify
        verify_data(engine)

        print("\n" + "=" * 55)
        print("MMDA LOADING PIPELINE COMPLETED")
        print("=" * 55)

    except Exception as error:

        print("\nPIPELINE FAILED")
        print(f"Error: {error}")

        sys.exit(1)

    finally:

        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    main()
