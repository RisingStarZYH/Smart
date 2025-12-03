import requests

def debug_song_access():
    song_name = "名前のない怪物"
    search_url = "http://music.163.com/api/search/get/web"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'http://music.163.com/',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    params = {'s': song_name, 'type': 1, 'offset': 0, 'total': 'true', 'limit': 1}
    
    try:
        print(f"Searching for {song_name}...")
        r = requests.post(search_url, headers=headers, data=params)
        data = r.json()
        
        if 'result' in data and 'songs' in data['result']:
            song = data['result']['songs'][0]
            song_id = song['id']
            print(f"Found Song: {song['name']} (ID: {song_id})")
            
            # Test Audio URL directly
            audio_url = f"http://music.163.com/song/media/outer/url?id={song_id}.mp3"
            print(f"\nTesting Audio URL: {audio_url}")
            
            # 1. Test without fake headers (simulating direct browser access - should fail/redirect)
            try:
                r_direct = requests.get(audio_url, allow_redirects=False)
                print(f"Direct Access Status: {r_direct.status_code}")
                print(f"Direct Location: {r_direct.headers.get('Location')}")
            except Exception as e:
                print(f"Direct Access Error: {e}")

            # 2. Test with fake headers (simulating our proxy)
            print("\nTesting with Proxy Headers...")
            r_proxy = requests.get(audio_url, headers=headers, stream=True, allow_redirects=True)
            print(f"Proxy Access Status: {r_proxy.status_code}")
            print(f"Final URL: {r_proxy.url}")
            print(f"Content-Type: {r_proxy.headers.get('Content-Type')}")
            print(f"Content-Length: {r_proxy.headers.get('Content-Length')}")
            
            # Read a bit to see if it's actually audio
            chunk = next(r_proxy.iter_content(1024))
            print(f"First 100 bytes hex: {chunk[:100].hex()}")
            
            # Check if it redirected to a '404' page or similar
            if "music.163.com/404" in r_proxy.url:
                print("RESULT: Redirected to 404 page (Copyright restricted)")
            elif r_proxy.status_code == 404:
                print("RESULT: 404 Not Found")
            elif r_proxy.headers.get('Content-Type') == 'text/html':
                print("RESULT: Returned HTML instead of Audio (Likely blocked)")
            else:
                print("RESULT: Seems OK?")

        else:
            print("Song not found in search")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_song_access()
