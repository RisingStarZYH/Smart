import requests

def test_direct_search():
    # The injahow API documentation or common usage seems to indicate:
    # /meting/?type=search&id=KEYWORD (where 'id' is used for the search term)
    # Let's try that.
    
    base_url = "https://api.injahow.cn/meting/"
    params = {
        'type': 'search',
        'server': 'kuwo',
        'id': '名前のない怪物'
    }
    
    print("Testing type=search & id=keyword...")
    try:
        r = requests.get(base_url, params=params, timeout=10)
        print(f"Status: {r.status_code}")
        # print(f"Content: {r.text[:500]}")
        
        try:
            data = r.json()
            print(f"Results found: {len(data)}")
            if len(data) > 0:
                print("First match:")
                print(data[0])
                
                # Get Play URL
                song_id = data[0]['id']
                url_params = {'type': 'url', 'server': 'kuwo', 'id': song_id}
                r_url = requests.get(base_url, params=url_params)
                print("\nURL Response:")
                print(r_url.json())
        except Exception as e:
            print(f"JSON Error: {e} - Content might be HTML")
            
    except Exception as e:
        print(f"Error: {e}")

    # Also try 'kugou'
    print("\nTesting Kugou...")
    params['server'] = 'kugou'
    try:
        r = requests.get(base_url, params=params, timeout=10)
        data = r.json()
        if len(data) > 0:
            print("Kugou match:")
            print(data[0])
            
            song_id = data[0]['id']
            url_params = {'type': 'url', 'server': 'kugou', 'id': song_id}
            r_url = requests.get(base_url, params=url_params)
            print("Kugou URL:")
            print(r_url.json())
    except Exception as e:
        print(f"Kugou Error: {e}")

if __name__ == "__main__":
    test_direct_search()
