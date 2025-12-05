import requests
import json

def test_xinhua_variants(keyword):
    session = requests.Session()
    
    # Common headers
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Connection": "keep-alive"
    }
    
    # Step 1: Visit main page
    try:
        session.get("http://so.news.cn/", headers=headers, timeout=10)
    except:
        pass

    api_url = "http://so.news.cn/getNews"
    params = {
        "keyword": keyword,
        "curPage": 1,
        "sortField": 0,
        "searchFields": 1,
        "lang": "cn"
    }
    
    # Variant 1: No X-Requested-With
    print("\nVariant 1: No X-Requested-With")
    h1 = headers.copy()
    h1["Referer"] = "http://so.news.cn/"
    h1["Accept"] = "application/json, text/plain, */*"
    try:
        resp = session.get(api_url, params=params, headers=h1, timeout=10)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200: print("Success!")
    except Exception as e:
        print(f"Error: {e}")

    # Variant 2: Full Referer
    print("\nVariant 2: Full Referer + X-Requested-With")
    from urllib.parse import quote
    encoded_keyword = quote(keyword)
    h2 = headers.copy()
    h2["Referer"] = f"http://so.news.cn/#search/0/{encoded_keyword}/1/"
    h2["X-Requested-With"] = "XMLHttpRequest"
    h2["Accept"] = "application/json, text/plain, */*"
    try:
        resp = session.get(api_url, params=params, headers=h2, timeout=10)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            print("Success!")
            try:
                print(json.dumps(resp.json(), indent=2, ensure_ascii=False))
            except:
                print(resp.text[:200])
        else:
             print(f"Response: {resp.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

    # Variant 4: Alternative API (XSWX)
    print("\nVariant 4: XSWX API (App API)")
    xswx_url = "https://xszg-pc.app.xinhuanet.com/api/home/original"
    
    # Test different fields
    fields_to_test = ["theme", "title", "content", "all", "news"]
    
    for field in fields_to_test:
        print(f"\nTesting field: {field}")
        xswx_data = {
            "query": keyword,
            "from": 0,
            "size": 5,
            "field": field
        }
        # JS doesn't show strict headers for this one, but let's try basic
        h4 = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Origin": "http://so.news.cn",
            "Referer": "http://so.news.cn/",
            "Content-Type": "application/json"
        }
        try:
            resp = requests.post(xswx_url, json=xswx_data, headers=h4, timeout=10)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    if data.get('code') == 200 and data.get('data'):
                        rows = data['data'].get('rows', [])
                        print(f"Found {len(rows)} results")
                        if rows:
                            print(f"First Title: {rows[0].get('title')}")
                            print(f"Journal: {rows[0].get('journalName')}")
                    else:
                        print(f"No data or error: {data.get('msg')}")
                except:
                    print(resp.text[:200])
            else:
                print(f"Response: {resp.text[:200]}")
        except Exception as e:
            print(f"Error: {e}")



    # Variant 6: Baidu Site Search
    print("\nVariant 6: Baidu Site Search (site:news.cn)")
    baidu_url = "https://www.baidu.com/s"
    baidu_params = {
        "wd": f"site:news.cn {keyword}"
    }
    baidu_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
        "Cookie": "BIDUPSID=1234567890;" # Sometimes helpful
    }
    try:
        resp = requests.get(baidu_url, params=baidu_params, headers=baidu_headers, timeout=10)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            # Simple regex to find links
            import re
            links = re.findall(r'href="(http://www\.news\.cn/[^"]+)"', resp.text)
            # Also try https
            links += re.findall(r'href="(https://www\.news\.cn/[^"]+)"', resp.text)
            # And typical news.cn subdomains
            links += re.findall(r'href="(http://\w+\.news\.cn/[^"]+)"', resp.text)
            
            unique_links = list(set(links))
            print(f"Found {len(unique_links)} potential links")
            for l in unique_links[:5]:
                print(f" - {l}")
    except Exception as e:
        print(f"Error: {e}")

    # Variant 7: Mobile User-Agent
    print("\nVariant 7: Mobile User-Agent on getNews")
    mobile_headers = headers.copy()
    mobile_headers["User-Agent"] = "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
    try:
        resp = requests.get(api_url, params=params, headers=mobile_headers, timeout=10)
        print(f"Status: {resp.status_code}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_xinhua_variants("成都")
