import pyncm
from pyncm import apis

def attempt_login():
    phone = "13359817763"
    password = "105823hehe"
    print(f"Attempting login for {phone}...")
    
    try:
        # Try standard login
        data = apis.login.LoginViaCellphone(phone, password)
        print("Login Response Code:", data.get('code'))
        
        if data.get('code') == 200:
            print("Login Success!")
            print("Nickname:", data['profile']['nickname'])
            print("VIP Type:", data['profile']['vipType'])
            
            # Save session
            with open('netease_session.dat', 'w') as f:
                f.write(pyncm.GetCurrentSession().dump())
            print("Session saved to netease_session.dat")
            
            # Test getting a song URL
            song_id = 27580678 # 名前のない怪物
            print(f"Fetching URL for {song_id}...")
            track_data = apis.track.GetTrackAudio(song_id, bitrate=320000)
            print("Track Data:", track_data)
            
        else:
            print("Login Failed.")
            print("Message:", data.get('message'))
            print("Full Response:", data)

    except Exception as e:
        print(f"Exception during login: {e}")

if __name__ == "__main__":
    attempt_login()
