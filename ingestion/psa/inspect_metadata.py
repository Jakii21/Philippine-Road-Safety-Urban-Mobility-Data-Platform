import requests
import json

API_URL = ("https://openstat.psa.gov.ph:443/PXWeb/api/v1/en/DB/3S/C17/0081H2BRCI0.px")

def inspect_metadata():
    try: 
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()

        metadata = response.json()

        print("API Connection Sucessful\n")

        print("Data set title:", metadata.get("title"))
        print("Here are Variables: ")

        for variable in metadata.get("variables",[]):
            print("Variable:", variable.get("text"))
            print("Code: ", variable.get("code"))
            print("Number of Values: ", len(variable.get("values", [])))

            print("Available Values:")

            for code, label in zip(variable.get("values", []), variable.get("valueTexts", [])):
                print(f"  {code}: {label}")

        with open("ingestion/psa/metadata.json", "w", 
                  encoding="utf-8") as file:
            json.dump(metadata, file, indent=4, ensure_ascii=False )

        print("\nMetadata saved ")

    except requests.exceptions.RequestException as error:
        print("API request Failed: ", error)

    except ValueError as error:
        print("Invalid Json response: ", error)

if __name__ == "__main__":
    inspect_metadata()


    
