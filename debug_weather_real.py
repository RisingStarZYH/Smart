import requests
import urllib3

urllib3.disable_warnings()

def test_geocoding(city):
    print(f"Testing city: {city}")
    
    # 1. Open-Meteo
    print("--- Open-Meteo ---")
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "zh", "format": "json"}
    try:
        resp = requests.get(url, params=params, timeout=10, verify=False)
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

    # 2. Nominatim
    print("\n--- Nominatim ---")
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": city,
        "format": "json",
        "limit": 1,
        "addressdetails": 1,
        "accept-language": "zh-CN"
    }
    headers = {"User-Agent": "TraeChatroomWeatherDebug/1.0"}
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=10, verify=False)
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_geocoding("北京")
    test_geocoding("北京朝阳")
