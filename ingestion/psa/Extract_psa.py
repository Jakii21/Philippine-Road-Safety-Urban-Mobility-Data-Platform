
import requests
import json
import csv
import os
import time

from datetime import datetime
from pathlib import Path


API_URL = (
    "https://openstat.psa.gov.ph:443/"
    "PXWeb/api/v1/en/DB/3S/C17/0081H2BRCI0.px"
)

OUTPUT_FOLDER = Path("data/bronze/psa")

# PSA Data Extraction Configuration
# TABLE 17.9: Road Crash Incidents in Metro Manila: 2018 to 2024
# Source: PSA OpenSTAT

# Characteristics codes to extract
# 0 = Number of Road Crash Incidents/Cases
CHARACTERISTICS = ["0"]

# Extraction years: 2018-2024 (7 years total)
# Indices: 0=2018, 1=2019, 2=2020, 3=2021, 4=2022, 5=2023, 6=2024
# Active configuration extracts all 7 years: YEARS = ["0", "1", "2", "3", "4", "5", "6"]
# Alternative: YEARS = ["5", "6"] (2023-2024 only)
YEARS = ["0", "1", "2", "3", "4", "5", "6"]  # All 7 years: 2018-2024

# Retry configuration for PSA API (Error 525 may occur)
MAX_RETRIES = 3
TIMEOUT = 90


def build_payload():
    return {
        "query": [
            {
                "code": "Characteristics",
                "selection": {
                    "filter": "item",
                    "values": CHARACTERISTICS
                }
            },
            {
                "code": "Year",
                "selection": {
                    "filter": "item",
                    "values": YEARS
                }
            }
        ],
        "response": {
            "format": "csv"
        }
    }


def request_psa_data():
    payload = build_payload()

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"PSA request attempt {attempt}/{MAX_RETRIES}")

            response = requests.post(
                API_URL,
                json=payload,
                headers={
                    "Content-Type": "application/json"
                },
                timeout=TIMEOUT
            )

            response.raise_for_status()

            if "csv" not in response.headers.get(
                "Content-Type", ""
            ).lower():
                raise ValueError("Unexpected response format.")

            if not response.text.strip():
                raise ValueError("PSA returned an empty response.")

            # Validate CSV contains statistical observations
            csv_reader = csv.reader(response.text.splitlines())
            csv_rows = list(csv_reader)

            if len(csv_rows) < 2:
                raise ValueError("CSV contains no statistical observations.")

            print("CSV validation successful.")
            print("Number of CSV rows:", len(csv_rows) - 1)

            return response.text

        except (
            requests.exceptions.RequestException,
            ValueError
        ) as error:
            print("Request failed:", error)

            if attempt < MAX_RETRIES:
                wait_time = 2 ** attempt
                print(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                raise

    return None


def save_raw_data(csv_data):
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    csv_path = OUTPUT_FOLDER / f"psa_road_crashes_{timestamp}.csv"
    metadata_path = OUTPUT_FOLDER / f"psa_metadata_{timestamp}.json"

    with open(csv_path, "w", encoding="utf-8-sig", newline="") as file:
        file.write(csv_data)

    metadata = {
        "source": "PSA OpenSTAT",
        "dataset": "TABLE 17.9 Road Crash Incidents in Metro Manila",
        "api_url": API_URL,
        "extracted_at": datetime.now().astimezone().isoformat(),
        "format": "csv",
        "characteristics": CHARACTERISTICS,
        "years": YEARS,
        "csv_file": csv_path.name,
        "extraction_status": "success"
    }

    with open(
        metadata_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(metadata, file, indent=4, ensure_ascii=False)

    print("\nRAW DATA SAVED")
    print("CSV:", csv_path)
    print("Metadata:", metadata_path)


def run_ingestion():
    print("PSA INGESTION STARTED")
    print("=" * 50)

    try:
        csv_data = request_psa_data()
        save_raw_data(csv_data)

        print("\nPSA INGESTION COMPLETED")

    except (
    requests.exceptions.RequestException,
    ValueError
) as error:
        print("\nPSA INGESTION FAILED")
        print("Reason:", error)


if __name__ == "__main__":
    run_ingestion()
