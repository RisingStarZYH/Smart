import requests
import urllib.parse

def debug_search():
    song_name = "TARINAI"
    search_url = "http://music.163.com/api/search/get/web"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'http://music.163.com/',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    params = {
        's': song_name,
        'type': 1,
        'offset': 0,
        'total': 'true',
        'limit': 1
    }
    
    print(f"Searching for {song_name}...")
    try:
        response = requests.post(search_url, headers=headers, data=params, timeout=5)
        data = response.json()
        
        if response.status_code == 200 and 'result' in data and 'songs' in data['result']:
            song = data['result']['songs'][0]
            print(f"Found song: {song['name']} by {song['artists'][0]['name']}")
            
            print("Album keys:", song.get('album', {}).keys())
            print("Album picUrl:", song.get('album', {}).get('picUrl'))
            print("Album blurPicUrl:", song.get('album', {}).get('blurPicUrl'))
            print("Album picId:", song.get('album', {}).get('picId'))
            
            image = song.get('album', {}).get('picUrl')
            if not image:
                print("No album pic, trying artist pic...")
                image = song['artists'][0].get('img1v1Url')
            
            print(f"Raw Image URL: {image}")
            
            if image:
                # Test downloading with Referer
                print("\nTesting download with Referer...")
                proxy_headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Referer': 'http://music.163.com/'
                }
                r = requests.get(image, headers=proxy_headers, stream=True)
                print(f"Download Status: {r.status_code}")
                print(f"Content-Type: {r.headers.get('Content-Type')}")
                print(f"Content-Length: {len(r.content)} bytes")
                
                # Save to file to verify visually (I can't see it, but I can check size)
                with open("debug_cover.jpg", "wb") as f:
                    f.write(r.content)
                print("Saved to debug_cover.jpg")
                
        else:
            print("Song not found")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_search()
