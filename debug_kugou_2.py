import requests

def debug_kugou_fix():
    # The previous error was "unknown type" because I used 'id'='名前のない怪物' with 'type'='search'.
    # For injahow, if type=search, the parameter should probably be 'keyword' or 's', NOT 'id'.
    # BUT in my first test `test_cross_search.py`, I tried `keyword` and it worked (Status 200) but failed JSON.
    # Let's retry with 'keyword' and print RAW to see why JSON failed.
    
    base_url = "https://api.injahow.cn/meting/"
    params = {
        'type': 'search',
        'server': 'kugou',
        'keyword': '名前のない怪物' # Correct param for search?
    }
    
    print("Retrying Injahow Kugou with 'keyword'...")
    try:
        r = requests.get(base_url, params=params, timeout=10)
        print(f"Status: {r.status_code}")
        print(f"Content-Type: {r.headers.get('Content-Type')}")
        print(f"Raw: {r.text[:500]}")
        
        if r.status_code == 200:
            # Check if it's valid JSON
            try:
                data = r.json()
                if isinstance(data, list) and len(data) > 0:
                    print("Found Kugou match!")
                    first = data[0]
                    print(f"Title: {first.get('name')}")
                    print(f"ID: {first.get('id')}")
                    
                    # Get URL
                    u_params = {'type': 'url', 'server': 'kugou', 'id': first.get('id')}
                    r_u = requests.get(base_url, params=u_params)
                    print("URL Raw:", r_u.text[:500])
                    if r_u.json().get('url'):
                        print(f"SUCCESS URL: {r_u.json().get('url')}")
            except Exception as e:
                print(f"JSON Error: {e}")
                
    except Exception as e:
        print(f"Req Error: {e}")

if __name__ == "__main__":
    debug_kugou_fix()
