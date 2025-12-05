import eventlet
eventlet.monkey_patch()

import sys
import os
sys.path.append(os.getcwd())

from app.utils.crawler import crawl_xinhua_news, crawl_baidu_news
import logging

# Configure logging to print to stdout
logging.basicConfig(level=logging.DEBUG)

def test_baidu():
    print("\n--- Testing Baidu Crawler ('科技') ---")
    try:
        results = crawl_baidu_news("科技")
        print(f"Baidu Results Count: {len(results)}")
        if len(results) > 0:
            print(f"First result: {results[0]}")
        else:
            print("Baidu returned 0 results.")
    except Exception as e:
        print(f"Baidu Exception: {e}")

def test_xinhua():
    print("\n--- Testing Xinhua Crawler ('科技') ---")
    try:
        results = crawl_xinhua_news("科技")
        print(f"Xinhua Results Count: {len(results)}")
        if len(results) > 0:
            print(f"First result: {results[0]}")
        else:
            print("Xinhua returned 0 results.")
    except Exception as e:
        print(f"Xinhua Exception: {e}")

if __name__ == "__main__":
    test_baidu()
    test_xinhua()