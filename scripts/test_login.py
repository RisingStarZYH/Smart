import pyncm
from pyncm import apis

def test_login():
    phone = "13359817763"
    password = "105823hehe"
    
    print("Attempting login...")
    try:
        # Login
        pyncm.GetCurrentSession().login(phone, password)
        
        # Check User Info
        user_info = apis.user.GetUserInfo(pyncm.GetCurrentSession().uid)
        print(f"Logged in as: {user_info['profile']['nickname']}")
        print(f"VIP Type: {user_info['profile']['vipType']}")
        
        # Test fetching "Nameless Monster" (ID: 27580678)
        song_id = 27580678
        print(f"\nFetching URL for song {song_id}...")
        # Standard quality
        data = apis.track.GetTrackAudio(song_id, bitrate=320000)
        
        if data['data'] and len(data['data']) > 0:
            info = data['data'][0]
            print(f"URL: {info['url']}")
            print(f"Size: {info['size']}")
            print(f"Type: {info['type']}")
            print(f"Level: {info['level']}")
            print(f"EncodeType: {info['encodeType']}")
            
            if info['url']:
                print("SUCCESS: Got URL!")
            else:
                print("FAILURE: URL is None (Copyright blocked or invalid session?)")
        else:
            print("No data returned")
            
    except Exception as e:
        print(f"Login Error: {e}")

if __name__ == "__main__":
    test_login()
