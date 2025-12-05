import requests

def check_image_access():
    # A sample Netease image URL from previous search
    img_url = "http://p1.music.126.net/6y-UleORITEDbvrOLV0Q8A==/5639395138885805.jpg"
    
    headers = {
        'Referer': 'http://127.0.0.1:5000/'
    }
    
    try:
        r = requests.get(img_url, headers=headers)
        print(f"Status with localhost referer: {r.status_code}")
        
        headers_empty = {}
        r2 = requests.get(img_url, headers=headers_empty)
        print(f"Status with empty referer: {r2.status_code}")
        
        headers_netease = {
             'Referer': 'http://music.163.com/'
        }
        r3 = requests.get(img_url, headers=headers_netease)
        print(f"Status with netease referer: {r3.status_code}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_image_access()
