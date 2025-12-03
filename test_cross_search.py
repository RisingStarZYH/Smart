import requests
import json

def test_cross_search():
    song_name = "名前のない怪物"
    
    # Try searching on Kuwo via Meting (using 'id' param for keyword in search mode is common in some meting wrappers, 
    # but official Meting is usually /search?keyword=...)
    # injahow meting usage: ?type=search&server=kuwo&id=keyword is NOT standard. 
    # Usually ?type=search&keyword=...&server=...
    
    # Let's try a few variations of the Meting API for search
    
    base_url = "https://api.injahow.cn/meting/"
    
    # Variation 1: type=search, keyword=name
    params1 = {
        'type': 'search',
        'server': 'kuwo',
        'keyword': song_name,
        'limit': 5
    }
    
    # Variation 2: type=search, id=name (some implementations use id as the query)
    params2 = {
        'type': 'search',
        'server': 'kuwo',
        'id': song_name,
        'limit': 5
    }
    
    print("--- Testing Kuwo Search ---")
    try:
        # Trying Variation 1
        print("Requesting Variation 1...")
        r = requests.get(base_url, params=params1, timeout=10)
        print(f"Status: {r.status_code}")
        print(f"Content: {r.text[:200]}")
        try:
            data = r.json()
            if isinstance(data, list) and len(data) > 0:
                print("Found results!")
                first = data[0]
                print(f"Title: {first.get('name')}")
                print(f"Artist: {first.get('artist')}")
                print(f"ID: {first.get('id')}")
                print(f"Source: {first.get('source')}")
                
                # Now try to get the play url for this ID
                # type=url&id=...&server=kuwo
                play_id = first.get('url_id', first.get('id')) # Sometimes ID is different
                print(f"Fetching URL for ID: {play_id}")
                
                url_params = {
                    'type': 'url',
                    'server': 'kuwo',
                    'id': play_id
                }
                r_url = requests.get(base_url, params=url_params, timeout=10)
                print(f"URL Response Status: {r_url.status_code}")
                print(f"URL Response Content-Type: {r_url.headers.get('Content-Type')}")
                print(f"URL Response Body: {r_url.text[:200]}")
                
                if r_url.json().get('url'):
                    print(f"Play URL: {r_url.json().get('url')}")
                
        except Exception as e:
            print(f"JSON Error: {e}")
            
    except Exception as e:
        print(f"Request Error: {e}")

if __name__ == "__main__":
    test_cross_search()
