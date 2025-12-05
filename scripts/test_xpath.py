import requests
from lxml import html

url = "https://app.xinhuanet.com/news/article.html?articleId=38435693fa44fd9d0f5899d5feb46e8c"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

try:
    resp = requests.get(url, headers=headers)
    resp.encoding = resp.apparent_encoding
    print(f"Status: {resp.status_code}")
    print(resp.text[:2000])
    
    # Search for script tags with data
    import re
    scripts = re.findall(r'<script[^>]*>(.*?)</script>', resp.text, re.DOTALL)
    for s in scripts:
        if 'articleId' in s or 'content' in s:
             print("Found script with keywords:")
             print(s[:500])
    
except Exception as e:
    print(e)
