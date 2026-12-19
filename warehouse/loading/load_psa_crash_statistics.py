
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
    / "psa"
    / "psa_road_crashes.parquet"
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

    print("Reading PSA Silver dataset...")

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

    print("\nValidating PSA records...")

    required_columns = [
        "year",
        "characteristic_code",
        "characteristic_label",
        "crash_count",
        "source_dataset",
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
        raise ValueError("PSA dataset is empty.")

    if df[required_columns].isnull().any().any():
        raise ValueError(
            "Required PSA columns contain NULL values."
        )

    if df.duplicated(
        subset=["year", "characteristic_code"]
    ).any():
        raise ValueError(
            "Duplicate year and characteristic combinations found."
        )

    if (df["crash_count"] < 0).any():
        raise ValueError(
            "Negative crash counts detected."
        )

    if not df["year"].between(1900, 2100).all():
        raise ValueError(
            "Invalid reporting year detected."
        )

    print("PSA validation: PASSED")

    return df


# =========================================================
# 5. TRANSFORM DATA
# =========================================================

def transform_data(df):

    print("\nPreparing records for Gold...")

    records = []

    for row in df.to_dict(orient="records"):

        records.append({
            "year": int(row["year"]),
            "characteristic_code": str(
                row["characteristic_code"]
            ),
            "characteristic_label": str(
                row["characteristic_label"]
            ),
            "crash_count": int(row["crash_count"]),
            "source_dataset": str(row["source_dataset"]),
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
        INSERT INTO gold.fact_crash_statistics (
            year,
            characteristic_code,
            characteristic_label,
            crash_count,
            source_dataset,
            source_file
        )
        VALUES (
            :year,
            :characteristic_code,
            :characteristic_label,
            :crash_count,
            :source_dataset,
            :source_file
        )
        ON CONFLICT (year, characteristic_code)
        DO UPDATE SET
            characteristic_label = EXCLUDED.characteristic_label,
            crash_count = EXCLUDED.crash_count,
            source_dataset = EXCLUDED.source_dataset,
            source_file = EXCLUDED.source_file,
            loaded_at = CURRENT_TIMESTAMP;
    """)

    with engine.begin() as connection:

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
            year,
            characteristic_code,
            characteristic_label,
            crash_count
        FROM gold.fact_crash_statistics
        ORDER BY year;
    """)

    with engine.connect() as connection:

        result = connection.execute(query)

        rows = result.fetchall()

    print(f"Records currently in Gold: {len(rows)}")

    for row in rows:
        print(row)

    return len(rows)


# =========================================================
# 8. MAIN PIPELINE
# =========================================================

def main():

    print("=" * 55)
    print("PSA SILVER-TO-GOLD LOADING PIPELINE")
    print("=" * 55)

    try:

        engine = create_database_engine()

        # Test database connection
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
        print("PSA LOADING PIPELINE COMPLETED")
        print("=" * 55)

    except Exception as error:

        print("\nPIPELINE FAILED")
        print(f"Error: {error}")

        sys.exit(1)

    finally:

        if "engine" in locals():
            engine.dispose()


if __name__ == "__main__":
    main()
