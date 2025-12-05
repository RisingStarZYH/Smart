import pyncm
from pyncm import apis

def test_login_fix():
    phone = "13359817763"
    password = "105823hehe"
    
    print("Attempting login...")
    try:
        # Correct login usage: pyncm.apis.login.LoginViaCellphone
        # pyncm.GetCurrentSession() manages the session but login is an API call
        data = apis.login.LoginViaCellphone(phone, password)
        
        if data['code'] == 200:
            print(f"Logged in as: {data['profile']['nickname']}")
            print(f"VIP Type: {data['profile']['vipType']}")
            
            # Test fetching "Nameless Monster" (ID: 27580678)
            song_id = 27580678
            print(f"\nFetching URL for song {song_id}...")
            
            # GetTrackAudio requires song_id as string or int
            track_data = apis.track.GetTrackAudio(song_id, bitrate=320000)
            
            if track_data['data'] and len(track_data['data']) > 0:
                info = track_data['data'][0]
                print(f"URL: {info['url']}")
                print(f"Size: {info['size']}")
                
                if info['url']:
                    print("SUCCESS: Got URL!")
                else:
                    print("FAILURE: URL is None")
        else:
            print(f"Login Failed: {data}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_login_fix()
