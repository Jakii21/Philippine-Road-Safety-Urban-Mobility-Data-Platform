
import requests
import json
import os

API_URL = (
    "https://openstat.psa.gov.ph:443/"
    "PXWeb/api/v1/en/DB/3S/C17/0081H2BRCI0.px"
)

payload = {
    "query": [
        {
            "code": "Characteristics",
            "selection": {
                "filter": "item",
                "values": ["0", "1", "2", "3", "60"]
            }
        },
        {
            "code": "Year",
            "selection": {
                "filter": "item",
                "values": ["5", "6"]
            }
        }
    ],
    "response": {
        "format": "json-stat2"
    }
}


def test_api_request():
    try:
        response = requests.post(
            API_URL,
            json=payload,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        print("PSA DATA REQUEST SUCCESSFUL")
        print("=" * 50)

        print("Response format:", data.get("class"))
        print("Dataset dimensions:", data.get("id"))
        print("Response keys:", list(data.keys()))

        # Save the raw API response
        output_folder = "data/bronze/psa"
        os.makedirs(output_folder, exist_ok=True)

        output_file = os.path.join(
            output_folder,
            "psa_test_response.json"
        )

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        print("\nRaw response saved to:", output_file)

    except requests.exceptions.RequestException as error:
        print("API request failed:", error)

        if error.response is not None:
            print("Response details:", error.response.text)

    except ValueError as error:
        print("Unable to decode JSON response:", error)


if __name__ == "__main__":
    test_api_request()
