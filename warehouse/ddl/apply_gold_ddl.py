"""Apply the Gold DDL to the PostgreSQL/PostGIS warehouse.

Usage (from the repository root, with the Docker container running):
    python warehouse/ddl/apply_gold_ddl.py

Reads every *.sql file in this directory in filename order and executes it
inside one transaction, then verifies that the four Gold tables exist with
the expected geometry type and SRID. Safe to re-run: the DDL is idempotent.
"""

from pathlib import Path
import os
import sys

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DDL_DIR = Path(__file__).resolve().parent

EXPECTED_TABLES = {
    "fact_crash_statistics",
    "fact_aadt_observations",
    "dim_road_segment",
    "dim_transport_stop",
}

EXPECTED_GEOMETRIES = {
    "dim_road_segment": ("LINESTRING", 4326),
    "dim_transport_stop": ("POINT", 4326),
}


load_dotenv(PROJECT_ROOT / ".env")


def create_database_engine():

    required_variables = [
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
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
        database=os.getenv("POSTGRES_DB"),
    )

    return create_engine(database_url)


def apply_ddl(engine):

    sql_files = sorted(DDL_DIR.glob("*.sql"))

    if not sql_files:
        raise FileNotFoundError(
            f"No .sql files found in {DDL_DIR}"
        )

    with engine.begin() as connection:

        for sql_file in sql_files:

            print(f"Applying {sql_file.name}...")

            connection.exec_driver_sql(
                sql_file.read_text(encoding="utf-8")
            )

    print(f"DDL files applied: {len(sql_files)}")


def verify_schema(engine):

    with engine.connect() as connection:

        tables = {
            row[0]
            for row in connection.execute(
                text("""
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = 'gold';
                """)
            ).fetchall()
        }

        missing = EXPECTED_TABLES - tables

        if missing:
            raise ValueError(
                f"Missing Gold tables after DDL: {sorted(missing)}"
            )

        print(f"Gold tables present: {len(tables)}")

        geometry_rows = connection.execute(
            text("""
                SELECT f_table_name, type, srid
                FROM geometry_columns
                WHERE f_table_schema = 'gold'
                ORDER BY f_table_name;
            """)
        ).fetchall()

        actual_geometries = {
            table_name: (geometry_type, int(srid))
            for table_name, geometry_type, srid in geometry_rows
        }

        for table_name, (expected_type, expected_srid) in EXPECTED_GEOMETRIES.items():

            actual = actual_geometries.get(table_name)

            if actual is None or actual[1] != expected_srid:
                raise ValueError(
                    f"geometry_columns mismatch for gold.{table_name}: "
                    f"expected SRID {expected_srid}, found {actual}"
                )

            # Row-level check: columns are generic geometry(Geometry, 4326),
            # so every populated row must be the expected type and SRID.
            # An empty table has nothing to check yet.
            found = {
                (str(geometry_type), int(srid))
                for geometry_type, srid in connection.execute(
                    text(f"""
                        SELECT DISTINCT GeometryType(geom), ST_SRID(geom)
                        FROM gold.{table_name}
                        WHERE geom IS NOT NULL;
                    """)
                ).fetchall()
            }

            if found and found != {(expected_type, expected_srid)}:
                raise ValueError(
                    f"Geometry mismatch for gold.{table_name}: "
                    f"expected only ({expected_type}, {expected_srid}), "
                    f"found {sorted(found)}"
                )

            print(
                f"  {table_name}: {expected_type} SRID {expected_srid} "
                f"(rows checked: {'yes' if found else 'empty table'})"
            )

    print("Gold geometry columns: PASSED")


def main():

    print("=" * 55)
    print("GOLD DDL APPLICATION")
    print("=" * 55)

    engine = None

    try:

        engine = create_database_engine()

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("\nPostgreSQL connection: SUCCESS")

        apply_ddl(engine)
        verify_schema(engine)

        print("\n" + "=" * 55)
        print("GOLD DDL APPLICATION COMPLETED")
        print("=" * 55)

    except Exception as error:

        print("\nDDL APPLICATION FAILED")
        print(f"Error: {error}")

        sys.exit(1)

    finally:

        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    main()
