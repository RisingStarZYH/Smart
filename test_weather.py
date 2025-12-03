import requests

def test_weather():
    city = "长沙"
    url = "http://api.yujn.cn/api/qqtq.php"
    params = {"msg": city} # Usually these simple APIs take 'msg' or 'city' or just the query as param. 
    # The user didn't specify the param name, but 'msg' is common for this specific API provider or just 'city'.
    # Let's try 'msg' first as it's a common convention for these "bot" APIs, or 'city'.
    # Actually, looking at the URL structure `qqtq.php`, it might just take the city name as a query param? 
    # Let's try a few variations.
    
    print("Testing with param 'msg'...")
    try:
        r = requests.get(url, params={"msg": city}, timeout=10)
        print(f"Status: {r.status_code}")
        print(f"Content Type: {r.headers.get('Content-Type')}")
        print("Body:")
        print(r.text)
    except Exception as e:
        print(f"Error: {e}")

    print("\nTesting with param 'city'...")
    try:
        r = requests.get(url, params={"city": city}, timeout=10)
        print(f"Status: {r.status_code}")
        print("Body:")
        print(r.text)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_weather()
