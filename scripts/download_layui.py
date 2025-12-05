import os
import requests

BASE_URL = "https://unpkg.com/layui@2.9.17/dist"
TARGET_DIR = "app/static/layui"

FILES = [
    "css/layui.css",
    "layui.js",
    "font/iconfont.ttf",
    "font/iconfont.woff",
    "font/iconfont.woff2"
]

def download_file(url_path):
    url = f"{BASE_URL}/{url_path}"
    local_path = os.path.join(TARGET_DIR, url_path)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    
    print(f"Downloading {url} to {local_path}...")
    try:
        resp = requests.get(url)
        if resp.status_code == 200:
            with open(local_path, 'wb') as f:
                f.write(resp.content)
            print("Success.")
        else:
            print(f"Failed: {resp.status_code}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR)
    
    for file_path in FILES:
        download_file(file_path)
