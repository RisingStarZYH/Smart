import requests
import json
import re

def explore_xinhua():
    urls = [
        "http://so.news.cn/",
        "https://so.news.cn/",
        "http://search.news.cn/",
        "http://so.news.cn/getNews"
    ]
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9"
    }

    for url in urls:
        print(f"\nTesting {url}...")
        try:
            resp = requests.get(url, headers=headers, timeout=5)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                print("Title:", re.search(r'<title>(.*?)</title>', resp.text, re.IGNORECASE).group(1) if re.search(r'<title>(.*?)</title>', resp.text, re.IGNORECASE) else "No Title")
                # Look for API endpoints in JS
                apis = re.findall(r'[\"\'](/[a-zA-Z0-9_/]+)[\"\']', resp.text)
                print("Potential APIs found:", apis[:5])
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    explore_xinhua()
