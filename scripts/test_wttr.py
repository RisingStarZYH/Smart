import requests
import json

def test_wttr():
    cities = ["翠屏区", "宜宾翠屏区", "长沙"]
    
    for city in cities:
        print(f"Testing {city} with wttr.in...")
        try:
            # wttr.in sometimes has issues with direct chinese chars in URL path with requests if not encoded, 
            # but requests usually handles it.
            url = f"https://wttr.in/{city}?format=j1"
            response = requests.get(url, timeout=10)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                current = data['current_condition'][0]
                print(f"Temp: {current['temp_C']}")
                print(f"Desc: {current['lang_zh'][0]['value']}")
                # wttr.in structure is deep.
            else:
                print("Failed")
        except Exception as e:
            print(f"Error: {e}")
        print("-" * 20)

if __name__ == "__main__":
    test_wttr()
