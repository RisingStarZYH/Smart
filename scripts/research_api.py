import requests

def test_apis():
    song_name = "名前のない怪物"
    
    # Potential APIs to test
    apis = [
        # Common free APIs (these URLs are hypothetical or based on common free API patterns)
        f"https://api.uomg.com/api/search.music?keyword={song_name}&type=kuwo",
        f"https://api.vvhan.com/api/music?name={song_name}&type=song",
        f"https://v2.xxapi.cn/api/kuwo?msg={song_name}",
        f"https://api.injahow.cn/meting/?type=url&id={song_name}&source=kuwo"
    ]
    
    print(f"Testing search for: {song_name}")
    
    for url in apis:
        print(f"\nTesting URL: {url}")
        try:
            r = requests.get(url, timeout=5)
            print(f"Status: {r.status_code}")
            print(f"Content-Type: {r.headers.get('Content-Type')}")
            try:
                print(f"JSON: {r.json()}")
            except:
                print(f"Text: {r.text[:200]}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_apis()
