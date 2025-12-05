import pyncm
from pyncm import apis
import time

def test_login_with_token():
    # Since direct login triggers CAPTCHA (code 8821), we can't easily bypass it without a GUI or QR code login.
    # However, the user provided credentials hoping for a backend login.
    # pyncm supports LoginViaQrcode, but that requires user interaction (scanning).
    
    # Let's try to see if we can bypass or if there's a way to use the previous session file if it exists (it doesn't yet).
    
    # The user explicitly gave password.
    # Maybe try LoginViaEmail if it's an email account? No, it's a phone number.
    
    # Wait, pyncm documentation says about CAPTCHA handling?
    # Or we can try to just use the `pyncm` internal session save if we can get a cookie.
    # BUT we don't have the cookie, only user/pass.
    
    # Let's try ONE more time with a different User-Agent or device info, maybe that helps?
    # pyncm sets a default one.
    
    # What if we just try to play the song WITHOUT login first using pyncm?
    # Sometimes pyncm has some default keys that might work better than my raw requests?
    # No, for VIP songs we need a VIP session.
    
    # Let's try to use `pyncm` to search and play without login, just to see if it behaves differently than my raw requests.
    
    print("Testing pyncm WITHOUT login...")
    try:
        song_id = 27580678
        track_data = apis.track.GetTrackAudio(song_id, bitrate=320000)
        print(f"Response: {track_data}")
        if track_data['code'] == 200 and track_data['data'][0]['url']:
            print("Miracle! It worked without login.")
        else:
            print("Expected failure without login.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_login_with_token()
