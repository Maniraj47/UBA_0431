import requests
import json

API_URL = "http://localhost:8000"
API_KEY = "1234"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def test_load_kb():
    print("1. Loading mathematical knowledge base...")
    data = {
        "text": """
prime(2).
prime(3).
prime(5).
prime(7).
prime(11).
prime(13).
even(2).
even(4).
even(6).
even(8).
even(10).
"""
    }
    response = requests.post(f"{API_URL}/load_kb", headers=HEADERS, json=data)
    print(json.dumps(response.json(), indent=2))
    print()

def test_query_prime():
    print("2. Query: Is 7 prime?")
    data = {"query": "prime(7)"}
    response = requests.post(f"{API_URL}/query", headers=HEADERS, json=data)
    print(json.dumps(response.json(), indent=2))
    print()

def test_sum():
    print("3. Query: What is the sum of 5 and 3?")
    data = {"query": "sum(X,5,3)"}
    response = requests.post(f"{API_URL}/query", headers=HEADERS, json=data)
    print(json.dumps(response.json(), indent=2))
    print()

def test_greater():
    print("4. Query: Is 10 greater than 5?")
    data = {"query": "greater(10,5)"}
    response = requests.post(f"{API_URL}/query", headers=HEADERS, json=data)
    print(json.dumps(response.json(), indent=2))
    print()

def test_natural_language():
    print("5. Natural Language: Is 8 even?")
    data = {"question": "Is 8 even?", "use_llm": False}
    response = requests.post(f"{API_URL}/ask", headers=HEADERS, json=data)
    print(json.dumps(response.json(), indent=2))
    print()

def test_product():
    print("6. Query: What is the product of 6 and 7?")
    data = {"query": "product(X,6,7)"}
    response = requests.post(f"{API_URL}/query", headers=HEADERS, json=data)
    print(json.dumps(response.json(), indent=2))
    print()

def test_view_kb():
    print("7. Current Knowledge Base:")
    response = requests.get(f"{API_URL}/kb", headers=HEADERS)
    kb = response.json()
    print(f"Facts: {len(kb['facts'])}")
    print(f"Rules: {len(kb['rules'])}")
    print(json.dumps(kb, indent=2)[:500] + "...")
    print()

if __name__ == "__main__":
    print("=== Testing Knowledge Representation API ===\n")
    try:
        test_load_kb()
        test_query_prime()
        test_sum()
        test_greater()
        test_natural_language()
        test_product()
        test_view_kb()
        print("=== All tests complete! ===")
    except requests.exceptions.ConnectionError:
        print("ERROR: Cannot connect to API. Make sure 'python app.py' is running!")
    except Exception as e:
        print(f"ERROR: {e}")
