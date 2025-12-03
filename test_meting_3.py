import requests

def test_meting_fallback():
    # It seems the injahow API is flaky or I'm using it wrong.
    # Let's try another one or try to be more robust.
    # https://api.i-meto.com/meting/api?server=kuwo&type=search&keyword=...
    
    # Or we can try to find the song ID from Netease, and IF Netease fails, 
    # we assume it's because of copyright, so we search elsewhere.
    
    # Let's try to hit the Meting API again with slightly different headers or verify the URL manually.
    # I'll try 'kugou' specifically as it often has free versions.
    
    # Another public Meting instance:
    url = "https://api.i-meto.com/meting/api"
    params = {
        'server': 'kugou',
        'type': 'search',
        'keyword': '名前のない怪物',
        'limit': 1
    }
    
    print("Testing i-meto.com (Kugou)...")
    try:
        r = requests.get(url, params=params, timeout=10)
        print(f"Status: {r.status_code}")
        print(f"Type: {r.headers.get('Content-Type')}")
        try:
            data = r.json()
            print(data)
            if len(data) > 0:
                song = data[0]
                print(f"Found: {song['name']} - {song['artist']}")
                # Get URL
                u_params = {'server': 'kugou', 'type': 'url', 'id': song['url_id']} # Kugou uses hash sometimes
                r_u = requests.get(url, params=u_params)
                print("URL Result:", r_u.json())
        except:
            print("Text:", r.text[:200])
            
    except Exception as e:
        print(e)

if __name__ == "__main__":
    test_meting_fallback()
