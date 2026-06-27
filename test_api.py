import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_route(name, payload):
    print("\n" + "=" * 60)
    print(f"RUNNING API TEST: {name}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print("=" * 60)
    try:
        response = requests.post(f"{BASE_URL}/plan-trip", json=payload)
        print(f"Status Code: {response.status_code}")
        print("Response Payload:")
        print(json.dumps(response.json(), indent=2))
    except Exception as e:
        print(f"API request failed: {e}")

if __name__ == "__main__":
    # Test 1: Successful Request (Budget 20000)
    test_route(
        "Test 1 - Valid Request within Budget (Expect Pondicherry approved)",
        {
            "budget": 20000,
            "source": "Mangalore",
            "days": 4,
            "preferences": ["beaches", "food"]
        }
    )
    
    # Test 2: Validation Error (Negative budget)
    test_route(
        "Test 2 - Validation Error (Negative budget, expect 400)",
        {
            "budget": -10000,
            "source": "Mangalore",
            "days": 4,
            "preferences": []
        }
    )
    
    # Test 3: Optimization Failure (Low Budget, expect 422)
    test_route(
        "Test 3 - Optimization Failure (Low budget, expect 422)",
        {
            "budget": 5000,
            "source": "Mangalore",
            "days": 4,
            "preferences": ["beaches"]
        }
    )
    
    # Test 4: High Budget (Expect instant Goa approval)
    test_route(
        "Test 4 - Valid Request with High Budget (Expect Goa approved)",
        {
            "budget": 50000,
            "source": "Mangalore",
            "days": 4,
            "preferences": ["beaches", "food"]
        }
    )
