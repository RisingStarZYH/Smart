import pyncm
from pyncm import apis
import time

def test_qr_real_flow():
    print("1. Getting UUID (Unikey)...")
    # Based on dir(): LoginQrcodeUnikey
    key_resp = apis.login.LoginQrcodeUnikey('1') # '1' is type?
    # Documentation says: LoginQrcodeUnikey(type=1)
    print(f"Key Response: {key_resp}")
    uuid = key_resp['unikey']
    print(f"UUID: {uuid}")
    
    # 2. Get QR URL (not image, but the url to encode)
    # Based on dir(): GetLoginQRCodeUrl
    # Actually pyncm might just return the url in LoginQrcodeUnikey response? No.
    # Let's check GetLoginQRCodeUrl doc/sig? Or just try it.
    # Actually, usually we construct it: https://music.163.com/login?codekey={uuid}
    # But let's see if there is a helper.
    # Wait, `GetLoginQRCodeUrl` is in the list.
    # And `LoginQrcodeCheck`.
    
    print("2. Getting QR URL...")
    # It seems pyncm 1.x might have slightly different signatures.
    # Let's try calling GetLoginQRCodeUrl(uuid)
    try:
        # pyncm seems to take just the uuid
        # Actually, inspecting pyncm source on github (if I could)
        # But let's try.
        qr_url_resp = apis.login.GetLoginQRCodeUrl(uuid) # Might be just string construction
        print(f"QR URL Resp: {qr_url_resp}") 
        # Usually returns {'data': {'qrurl': '...'}}
        qr_url = qr_url_resp['data']['qrurl']
        print(f"QR URL: {qr_url}")
    except Exception as e:
        print(f"Error getting URL: {e}")
        # Fallback: construct manually
        qr_url = f"https://music.163.com/login?codekey={uuid}"
        print(f"Fallback QR URL: {qr_url}")

    # 3. Check Status
    print("3. Checking Status...")
    status_resp = apis.login.LoginQrcodeCheck(uuid)
    print(f"Status: {status_resp}")
    # Should be code 801 (Waiting)
    
    # If I scanned it now (if I printed the QR), it would change.
    
if __name__ == "__main__":
    test_qr_real_flow()
