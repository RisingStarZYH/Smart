import requests
import json

def test_netease_search(keyword):
    url = "http://music.163.com/api/search/get/web"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'http://music.163.com/',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    params = {
        's': keyword,
        'type': 1,
        'offset': 0,
        'total': 'true',
        'limit': 3 
    }
    
    try:
        response = requests.post(url, headers=headers, data=params, timeout=5)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            
            if 'result' in data and 'songs' in data['result'] and len(data['result']['songs']) > 0:
                for i, song in enumerate(data['result']['songs']):
                    print(f"--- Song {i+1} ---")
                    song_id = song['id']
                    name = song['name']
                    artists = [artist['name'] for artist in song['artists']]
                    
                    # Try to find image
                    album_img = song.get('album', {}).get('picUrl')
                    if not album_img:
                        # Fallback to artist image
                         album_img = song['artists'][0].get('img1v1Url')
                    
                    print(f"Found: {name} - {', '.join(artists)}")
                    print(f"ID: {song_id}")
                    print(f"Image: {album_img}")
                    
                    # Test Play URL
                    play_url = f"http://music.163.com/song/media/outer/url?id={song_id}.mp3"
                    print(f"Play URL: {play_url}")
                    
                    # We only check the first one fully
                    if i == 0:
                         try:
                            r_play = requests.head(play_url, allow_redirects=True, timeout=5)
                            print(f"Play URL Status: {r_play.status_code}")
                            print(f"Final URL: {r_play.url}")
                         except:
                             print("Failed to check play URL")
            else:
                print("No songs found.")
        else:
            print("Request failed.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Searching for '周杰伦 稻香'...")
    test_netease_search("周杰伦 稻香")
