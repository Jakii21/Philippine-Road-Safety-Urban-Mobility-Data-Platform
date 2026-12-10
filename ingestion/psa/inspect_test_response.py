
import json

FILE_PATH = "data/bronze/psa/psa_test_response.json"


def inspect_response():
    with open(FILE_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    print("DIMENSION DETAILS")
    print("=" * 50)

    for dimension_name in data["id"]:
        dimension = data["dimension"][dimension_name]
        category = dimension.get("category", {})

        print(f"\nDimension: {dimension_name}")
        print("Index:", category.get("index"))
        print("Labels:", category.get("label"))

    print("\nVALUE DETAILS")
    print("=" * 50)

    print("Size:", data.get("size"))
    print("Value:", data.get("value"))
    print("Number of values:", len(data.get("value", [])))

    print("\nSTATUS DETAILS")
    print("=" * 50)

    print("Status:", data.get("status"))

    print("\nCOMPLETE JSON RESPONSE")
    print("=" * 50)

    print(json.dumps(data, indent=4, ensure_ascii=False))


if __name__ == "__main__":
    inspect_response()
