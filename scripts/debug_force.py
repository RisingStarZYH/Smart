import requests

def debug_netease_force():
    # Using a known Netease API that might work for some songs or finding a replacement
    # Let's try to search on a reliable free API if possible, or just check if we can "force" the Netease one.
    
    # Some users report that using the 'http' protocol instead of 'https' helps, or specific headers.
    # But usually, the 'outer' link is strict.
    
    # Let's try to find a working "Meting" instance or similar.
    # https://api.i-meto.com/meting/api?server=netease&type=url&id=...
    
    song_id = "27580678" # Nameless Monster
    
    apis = [
        f"https://api.i-meto.com/meting/api?server=netease&type=url&id={song_id}",
        f"https://api.injahow.cn/meting/?server=netease&type=url&id={song_id}",
        # Try Kuwo search for the same song
        f"http://search.kuwo.cn/r.s?all={requests.utils.quote('名前のない怪物')}&ft=music&itemset=web_2013&client=kt&rformat=json&encoding=utf8"
    ]
    
    for url in apis:
        print(f"\nTesting: {url}")
        try:
            r = requests.get(url, timeout=5)
            print(f"Status: {r.status_code}")
            print(f"Content-Type: {r.headers.get('Content-Type')}")
            print(f"Text: {r.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    debug_netease_force()
