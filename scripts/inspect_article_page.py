import requests
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def inspect_article_page():
    # URL from the previous output
    url = "https://xszg-pc.app.xinhuanet.com/work/origin/1971502862070657025?type=original_cn"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }
    
    try:
        print(f"Fetching article page: {url}")
        resp = requests.get(url, headers=headers, timeout=10, verify=False)
        print(f"Status Code: {resp.status_code}")
        
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, 'html.parser')
            # Look for img tags
            imgs = soup.find_all('img')
            print(f"Found {len(imgs)} images.")
            for img in imgs:
                src = img.get('src')
                print(f"Image src: {src}")
                
            # Also check for og:image meta tag
            og_image = soup.find('meta', property='og:image')
            if og_image:
                print(f"og:image: {og_image.get('content')}")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_article_page()
