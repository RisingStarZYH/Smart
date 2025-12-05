import requests

def test_apis():
    city = "翠屏区"
    
    apis = [
        f"https://api.vvhan.com/api/weather?city={city}",
        f"https://api.uomg.com/api/weather?city={city}&type=json"
    ]
    
    for url in apis:
        print(f"Testing {url}...")
        try:
            response = requests.get(url, timeout=5)
            response.encoding = 'utf-8'
            print(f"Status: {response.status_code}")
            print(f"Content: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")
        print("-" * 20)

if __name__ == "__main__":
    test_apis()
