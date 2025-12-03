import requests
import urllib.parse

def check_trial_and_fix():
    # Since free APIs are blocking or unreliable, we have to assume:
    # 1. If Netease returns 404, it's blocked.
    # 2. If Netease works but user complains about 30s (which we can't detect easily), we need a "Force Full" mode.
    
    # The best bet without a paid API is to try multiple free Meting instances until one works, 
    # or use a different source like 'kugou' via 'injahow' (which worked partially before but failed JSON parsing, maybe it returned nothing?).
    
    # Let's try 'injahow' again with 'kugou' but print RAW text to see what's wrong.
    
    base_url = "https://api.injahow.cn/meting/"
    params = {
        'type': 'search',
        'server': 'kugou',
        'id': '名前のない怪物'
    }
    
    print("Retrying Injahow Kugou...")
    try:
        r = requests.get(base_url, params=params, timeout=10)
        print(f"Status: {r.status_code}")
        print(f"Content-Type: {r.headers.get('Content-Type')}")
        print(f"Raw: {r.text[:500]}") # Print raw to debug
        
        if r.status_code == 200:
            try:
                data = r.json()
                if len(data) > 0:
                    print("Found Kugou match!")
                    song_id = data[0]['id'] # For Kugou, ID is hash usually
                    # Get URL
                    u_params = {'type': 'url', 'server': 'kugou', 'id': song_id}
                    r_u = requests.get(base_url, params=u_params)
                    print("URL Raw:", r_u.text[:500])
                    url_data = r_u.json()
                    if url_data.get('url'):
                        print(f"SUCCESS URL: {url_data['url']}")
                    else:
                        print("No URL in response")
            except Exception as e:
                print(f"JSON Error: {e}")

    except Exception as e:
        print(f"Req Error: {e}")

if __name__ == "__main__":
    check_trial_and_fix()
