import requests
import json

def debug_detail():
    # Step 1: Search to get ID
    song_name = "TARINAI"
    search_url = "http://music.163.com/api/search/get/web"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'http://music.163.com/',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    params = {'s': song_name, 'type': 1, 'offset': 0, 'total': 'true', 'limit': 1}
    
    try:
        print("Searching...")
        r = requests.post(search_url, headers=headers, data=params)
        data = r.json()
        song_id = data['result']['songs'][0]['id']
        print(f"Song ID: {song_id}")
        
        # Step 2: Get Detail
        detail_url = f"http://music.163.com/api/song/detail/?id={song_id}&ids=[{song_id}]"
        print(f"Fetching detail from {detail_url}...")
        r2 = requests.get(detail_url, headers=headers)
        data2 = r2.json()
        
        if 'songs' in data2 and len(data2['songs']) > 0:
            song_detail = data2['songs'][0]
            album = song_detail.get('album', {})
            print("Detail Album picUrl:", album.get('picUrl'))
            print("Detail Album picId:", album.get('picId'))
            print("Detail Album name:", album.get('name'))
        else:
            print("No detail found")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_detail()
