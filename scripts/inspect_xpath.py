import requests
from lxml import html
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def test_xpath():
    url = "https://xszg-pc.app.xinhuanet.com/work/origin/1971502862070657025?type=original_cn"
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Mobile Safari/537.36",
    }
    
    try:
        print(f"Fetching {url}...")
        resp = requests.get(url, headers=headers, timeout=10, verify=False)
        resp.encoding = 'utf-8'
        
        if resp.status_code == 200:
            tree = html.fromstring(resp.content)
            
            # Try to find title
            titles = tree.xpath('//h1')
            if titles:
                print(f"Title (//h1): {titles[0].text_content().strip()}")
            else:
                print("Title (//h1) not found")
                
            titles_class = tree.xpath('//*[contains(@class, "title")]')
            print(f"Found {len(titles_class)} elements with class 'title'")
            for t in titles_class[:3]:
                print(f" - Tag: {t.tag}, Text: {t.text_content().strip()[:50]}")

            # Try to find content
            # Common content containers
            content_ids = ['content', 'article', 'detail', 'main']
            for cid in content_ids:
                nodes = tree.xpath(f'//*[@id="{cid}"]')
                if nodes:
                    print(f"Found element with id='{cid}': {nodes[0].tag}")
                    
            content_classes = ['content', 'article', 'detail', 'main', 'text']
            for ccls in content_classes:
                nodes = tree.xpath(f'//*[contains(@class, "{ccls}")]')
                if nodes:
                    print(f"Found {len(nodes)} elements with class containing '{ccls}'")
                    
            # Dump some of the body to see structure
            print("\n--- HTML Body Snippet ---")
            body = tree.xpath('//body')
            if body:
                print(html.tostring(body[0], encoding='unicode')[:1000])
            
        else:
            print(f"Failed: {resp.status_code}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_xpath()
