import requests

def test_weather():
    cities = ["翠屏区", "宜宾翠屏区", "朝阳区", "北京朝阳"]
    api_url = "http://api.yujn.cn/api/qqtq.php"
    
    for city in cities:
        print(f"Testing {city}...")
        try:
            response = requests.get(api_url, params={'msg': city}, timeout=10)
            response.encoding = 'utf-8'
            print(f"Status: {response.status_code}")
            print(f"Content: {response.text[:200]}") # Print first 200 chars
        except Exception as e:
            print(f"Error: {e}")
        print("-" * 20)

if __name__ == "__main__":
    test_weather()
