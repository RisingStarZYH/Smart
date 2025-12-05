import requests
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def inspect_api():
    url = "https://xszg-pc.app.xinhuanet.com/api/home/original"
    data = {
        "query": "科技",
        "from": 0,
        "size": 5,
        "field": "title"
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "http://so.news.cn/",
        "Origin": "http://so.news.cn",
        "Content-Type": "application/json"
    }

    try:
        print("Sending request to Xinhua App API...")
        resp = requests.post(url, json=data, headers=headers, timeout=10, verify=False)
        print(f"Status Code: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            if data.get('code') == 200 and data.get('data'):
                rows = data['data'].get('rows', [])
                if rows:
                    print(f"\nFound {len(rows)} items. Inspecting first item keys:")
                    first_item = rows[0]
                    print(json.dumps(first_item, indent=2, ensure_ascii=False))
                else:
                    print("No rows found.")
            else:
                print("API returned error code or no data.")
        else:
            print("Request failed.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_api()
