import requests
import json

BASE_URL = "http://localhost:5001/api"

# 1. Add Rule
rule_data = {
    "site_name": "新华网",
    "domain": "app.xinhuanet.com",
    "title_xpath": "//title/text()",
    "content_xpath": "//div[@id='detail-content'] | //meta[@name='description']/@content",
    "headers": '{"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}'
}
print("Adding rule...")
try:
    resp = requests.post(f"{BASE_URL}/rules", json=rule_data)
    print(resp.json())
except Exception as e:
    print(f"Add rule failed: {e}")

# 2. Test Deep Crawl
item = {
    "source_name": "新华网",
    "source_url": "https://app.xinhuanet.com/news/article.html?articleId=38435693fa44fd9d0f5899d5feb46e8c",
    "title": "Test Title",
    "keyword": "Test"
}
print("Testing deep crawl...")
try:
    resp = requests.post(f"{BASE_URL}/collection/deep", json={"item": item})
    print(resp.status_code)
    print(resp.json())
except Exception as e:
    print(f"Deep crawl failed: {e}")
