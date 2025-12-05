import sys
import os
sys.path.append(os.getcwd())

from app.utils.crawler import crawl_xinhua_news
import json

def verify():
    print("Testing crawl_xinhua_news with keyword '成都'...")
    results = crawl_xinhua_news("成都")
    print(f"Found {len(results)} results.")
    
    for i, res in enumerate(results[:5]):
        print(f"\nResult {i+1}:")
        print(f"Title: {res.get('title')}")
        print(f"Source: {res.get('source')}")
        print(f"URL: {res.get('url')}")
        print(f"Time: {res.get('time')}")

if __name__ == "__main__":
    verify()