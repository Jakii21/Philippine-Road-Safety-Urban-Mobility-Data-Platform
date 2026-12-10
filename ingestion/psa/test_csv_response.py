
import requests
import time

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
                "values": ["0", "1", "2", "3"]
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
        "format": "csv"
    }
}



def test_csv_request():
    try:
        print("Waiting before retrying PSA...")
        time.sleep(60)

        response = requests.post(
            API_URL,
            json=payload,
            headers={
                "Content-Type": "application/json"
            },
            timeout=90
        )

        response.raise_for_status()

        print("CSV REQUEST SUCCESSFUL")
        print("=" * 50)
        print("Status code:", response.status_code)
        print("Content type:", response.headers.get("Content-Type"))

        print("\nCSV RESPONSE:")
        print(response.text)

    except requests.exceptions.RequestException as error:
        print("API request failed:", error)

        if error.response is not None:
            print("Response details:", error.response.text)


if __name__ == "__main__":
    test_csv_request()
