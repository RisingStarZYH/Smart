import pyncm
from pyncm import apis
import time

def test_qr_login_flow():
    print("1. Getting QR Key...")
    # Get UUID/Key
    # Note: pyncm's LoginViaQrcode is a wrapper that does blocking wait.
    # We need non-blocking steps for the web app.
    # Let's look at how to break it down.
    
    # Based on pyncm source code structure (usually):
    # apis.login.GetQRKey() -> returns {'data': {'unikey': '...'}}
    
    try:
        key_resp = apis.login.GetQRKey()
        print(f"Key Response: {key_resp}")
        key = key_resp['data']['unikey']
        print(f"Key: {key}")
        
        # 2. Get QR URL/Content
        # apis.login.GetQRContent(key) -> returns url to be encoded in QR
        content_resp = apis.login.GetQRContent(key)
        print(f"Content Response: {content_resp}")
        qr_url = content_resp['data']['qrurl']
        print(f"QR URL: {qr_url}")
        
        # 3. Check Status
        # apis.login.CheckQRStatus(key)
        print("Checking status (should be 801 - waiting for scan)...")
        status_resp = apis.login.CheckQRStatus(key)
        print(f"Status Response: {status_resp}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_qr_login_flow()
