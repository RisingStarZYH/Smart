import qrcode
import io
import base64
from pyncm import apis
import traceback

def test_logic():
    try:
        print("Testing LoginQrcodeUnikey(1)...")
        # Test with integer 1 as in app.py
        key_resp = apis.login.LoginQrcodeUnikey(1)
        print(f"Resp: {key_resp}")
        
        if 'unikey' not in key_resp:
            print("unikey missing in response!")
            return

        uuid = key_resp['unikey']
        print(f"UUID: {uuid}")
        
        qr_url = f"https://music.163.com/login?codekey={uuid}"
        print(f"URL: {qr_url}")
        
        qr = qrcode.QRCode(version=1, box_size=10, border=1)
        qr.add_data(qr_url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        print("Image generated successfully.")
        
    except Exception as e:
        print(f"FAILED: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_logic()
