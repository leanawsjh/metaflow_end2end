import requests
import json
import sys

# Default URL
URL = "http://localhost:8000/predict"

# Allow URL override from command line
if len(sys.argv) > 1:
    URL = sys.argv[1]

# Sample data (Class 0)
data = {
    "alcohol": 13.71,
    "malic_acid": 1.86,
    "ash": 2.36,
    "alcalinity_of_ash": 16.6,
    "magnesium": 101.0,
    "total_phenols": 2.61,
    "flavanoids": 2.88,
    "nonflavanoid_phenols": 0.27,
    "proanthocyanins": 1.69,
    "color_intensity": 3.8,
    "hue": 1.11,
    "od280_od315_of_diluted_wines": 4.0,
    "proline": 1035.0
}

print(f"Sending request to {URL}...")
print(f"Data: {json.dumps(data, indent=2)}")

try:
    response = requests.post(URL, json=data)
    response.raise_for_status()
    
    result = response.json()
    print("\nResponse:")
    print(json.dumps(result, indent=2))
    
except requests.exceptions.RequestException as e:
    print(f"\nError: {e}")
    if hasattr(e, 'response') and e.response is not None:
        print(f"Status Code: {e.response.status_code}")
        print(e.response.text)
