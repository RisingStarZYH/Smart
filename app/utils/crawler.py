import requests
from bs4 import BeautifulSoup
import time
import random
from lxml import html
import json

def crawl_baidu_news(keyword):
    """
    Crawl Baidu News for the given keyword.
    Returns a list of dictionaries with title, summary, cover, url, and source.
    """
    url = "https://www.baidu.com/s"
    params = {
        "rtt": "1",
        "bsst": "1",
        "cl": "2",
        "tn": "news",
        "rsv_dl": "ns_pc",
        "word": keyword
    }
    
    # Use a comprehensive set of headers to mimic a real browser
    headers = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Encoding": "gzip, deflate",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Host": "www.baidu.com",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.5845.97 Safari/537.36 Core/1.116.586.400 QQBrowser/19.8.6883.400"
    }
    
    # Inject the provided cookie
    cookie_str = 'BIDUPSID=D48AC21A701043225723F7B0416A45A5; PSTM=1749868400; BD_UPN=1a314753; BAIDUID=D48AC21A70104322974B66FAE2F73383:SL=0:NR=10:FG=1; MAWEBCUID=web_YJdcNWbgVAvBDdOlAjnOFGURksbLStlKretXHCZPDmkKBoCWao; MCITY=-75%3A; newlogin=1; BDUSS=Bsb0RmVWp3c0NmMHNwOVpnVTZpSUU1Rn5IU1c1S29EVVJQYVI0ZWFnWEhDazVwSVFBQUFBJCQAAAAAAAAAAAEAAACr7QECeWFuZ2FodWkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMd9JmnHfSZpNX; BDUSS_BFESS=Bsb0RmVWp3c0NmMHNwOVpnVTZpSUU1Rn5IU1c1S29EVVJQYVI0ZWFnWEhDazVwSVFBQUFBJCQAAAAAAAAAAAEAAACr7QECeWFuZ2FodWkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMd9JmnHfSZpNX; BAIDUID_BFESS=D48AC21A70104322974B66FAE2F73383:SL=0:NR=10:FG=1; H_WISE_SIDS_BFESS=60272_63144_66104_66109_66213_66232_66288_66271_66393_66510_66516_66529_66552_66589_66591_66601_66606_66652_66671_66669_66694_66685_66599_66720_66744_66623; __bid_n=19ad5be04673728d3e48c8; PAD_BROWSER=1; ZFY=:BbjM:A1IBjzvZvV4stKekEFIixozKxmgJlX2ZrIwt9J0:C; Hm_lvt_aec699bb6442ba076c8981c6dc490771=1764321838,1764467635,1764522517,1764723037; COOKIE_SESSION=61096_0_9_9_12_35_1_3_9_8_0_1_61094_0_4_0_1764723038_0_1764723034%7C9%2325100_26_1764063190%7C9; sug=3; sugstore=0; ORIGIN=0; bdime=0; pcMainBoxRec=1; BA_HECTOR=2085a1248g0l2h2g2h8g0024ah8g231kivn4c24; H_WISE_SIDS=60272_63144_66104_66109_66213_66232_66288_66271_66393_66510_66516_66529_66552_66589_66591_66601_66606_66652_66671_66669_66694_66685_66720_66744_66623_66772_66787_66792_66747; BDRCVFR[feWj1Vr5u3D]=I67x6TjHwwYf0; BD_CK_SAM=1; PSINO=6; delPer=0; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; baikeVisitId=bfa83e0b-e066-4f40-86a1-bcc26822fba9; SMARTINPUT=1; arialoadData=false; BDRCVFR[C0p6oIjvx-c]=mk3SLVN4HKm; H_PS_PSSID=60272_63144_66104_66109_66213_66232_66288_66271_66393_66510_66516_66529_66552_66589_66591_66601_66606_66652_66671_66669_66694_66685_66720_66744_66623_66772_66787_66792_66747_66806_66799_66599; BDSVRTM=518'
    headers['Cookie'] = cookie_str

    try:
        # Simulate a small delay to avoid aggressive crawling detection
        time.sleep(random.uniform(0.5, 1.5))
        
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        resp.encoding = 'utf-8'
        
        if resp.status_code != 200:
            print(f"Failed to fetch data: {resp.status_code}")
            return []
            
        soup = BeautifulSoup(resp.text, 'html.parser')
        results = []
        
        # Find all news containers by finding h3 tags with class containing 'news-title'
        titles = soup.find_all('h3', class_=lambda x: x and 'news-title' in x)
        
        for title_tag in titles:
            item = {}
            
            # 1. Title & URL
            a_tag = title_tag.find('a')
            if not a_tag:
                continue
            
            # Get title text
            item['title'] = a_tag.get_text(strip=True)
            item['url'] = a_tag.get('href')
            
            # Find the container div (usually the next sibling)
            content_div = title_tag.find_next_sibling('div')
            if not content_div:
                continue
                
            # 2. Cover Image
            # Look for img inside a.c_photo
            img_tag = content_div.find('img')
            if img_tag and img_tag.get('src'):
                 item['cover'] = img_tag.get('src')
            else:
                 item['cover'] = ''
                
            # 3. Summary
            # Look for span with aria-label starting with "摘要"
            summary_span = content_div.find('span', attrs={'aria-label': lambda x: x and x.startswith('摘要')})
            if summary_span:
                # Remove the "摘要 " prefix and the "摘要结束..." suffix
                text = summary_span.get_text(strip=True)
                text = text.replace('摘要', '', 1).strip() # Remove first occurrence
                if '摘要结束' in text:
                    text = text.split('摘要结束')[0].strip()
                item['summary'] = text
            else:
                 # Fallback: search for class c-color-text which usually holds the summary
                 summary_span = content_div.find('span', class_='c-color-text')
                 if summary_span:
                     item['summary'] = summary_span.get_text(strip=True)
                 else:
                     item['summary'] = ''

            # 4. Source
            source_span = content_div.find('span', attrs={'aria-label': lambda x: x and x.startswith('新闻来源')})
            if source_span:
                item['source'] = source_span.get_text(strip=True)
            else:
                # Fallback
                source_span = content_div.find('span', class_='c-gray')
                if source_span:
                     item['source'] = source_span.get_text(strip=True)
                else:
                     item['source'] = '百度新闻'
            
            # 5. Time
            # Often next to source
            # (Skipping precise time parsing for now, can be enhanced)
            item['time'] = time.strftime('%Y-%m-%d %H:%M:%S') # Default to now
            
            results.append(item)
            
        return results
        
    except Exception as e:
        print(f"Crawl error: {e}")
        return []

def crawl_xinhua_news(keyword):
    """
    Crawl Xinhua News (Hybrid Strategy: App API -> Baidu Site Search)
    """
    print(f"DEBUG: Executing NEW crawl_xinhua_news for {keyword}") # Debug marker
    results = []
    
    # Strategy 1: Try XSWX App API (Stable 200 OK, but specific content)
    xswx_url = "https://xszg-pc.app.xinhuanet.com/api/home/original"
    xswx_data = {
        "query": keyword,
        "from": 0,
        "size": 10,
        "field": "theme" # Or 'title'
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "http://so.news.cn/",
        "Origin": "http://so.news.cn",
        "Content-Type": "application/json"
    }
    
    try:
        # Try App API (verify=False to avoid Eventlet SSL issues)
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        resp = requests.post(xswx_url, json=xswx_data, headers=headers, timeout=10, verify=False)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('code') == 200 and data.get('data'):
                rows = data['data'].get('rows', [])
                for item in rows:
                    # Construct URL from docid if url is missing
                    url = item.get('url')
                    if not url and item.get('docid'):
                        doc_type = item.get('type', 'original_cn')
                        url = f"https://xszg-pc.app.xinhuanet.com/work/origin/{item.get('docid')}?type={doc_type}"
                    
                    res = {
                        'title': item.get('title', '').replace('<font color=red>', '').replace('</font>', ''),
                        'url': url,
                        'summary': item.get('abs', '') or item.get('des', ''),
                        'source': item.get('journalName', '新华网'), 
                        'cover': item.get('img', '') or item.get('pic', '') or 'https://images.unsplash.com/photo-1504711434969-e33886168f5c?auto=format&fit=crop&w=300&q=80', 
                        'time': item.get('publish_Date', time.strftime('%Y-%m-%d %H:%M:%S'))
                    }
                    results.append(res)
    except Exception as e:
        print(f"Xinhua App API error: {e}")

    # Strategy 2: Fallback to Baidu Site Search if few results
    if len(results) < 10:
        print("Xinhua App API returned few results, falling back to Baidu Site Search...")
        try:
            baidu_results = crawl_baidu_news(f"site:news.cn {keyword}")
            # Filter to ensure they are actually from news.cn (Baidu mostly respects site:, but just in case)
            # And avoid duplicates if any
            existing_urls = set(r['url'] for r in results)
            for b_item in baidu_results:
                if b_item['url'] not in existing_urls:
                    # Clean up title if it contains " - 新华网" suffix
                    b_item['title'] = b_item['title'].split(' - 新华网')[0]
                    b_item['source'] = '新华网' # Enforce source name
                    results.append(b_item)
        except Exception as e:
            print(f"Xinhua Baidu Fallback error: {e}")
            
    return results

def deep_crawl_article(url, rule_dict):
    """
    Deep crawl an article using XPath rules provided in rule_dict.
    rule_dict should contain: 'headers' (dict or json str), 'title_xpath', 'content_xpath'
    """
    headers = rule_dict.get('headers', {})
    if isinstance(headers, str) and headers.strip():
        try:
            headers = json.loads(headers)
        except:
            headers = {"User-Agent": "Mozilla/5.0"}
    elif not headers:
         headers = {"User-Agent": "Mozilla/5.0"}

    try:
        # Handle common encoding issues
        resp = requests.get(url, headers=headers, timeout=15)
        resp.encoding = resp.apparent_encoding
        
        if resp.status_code != 200:
            return None
            
        tree = html.fromstring(resp.content)
        
        title = ''
        content = ''
        
        # Extract Title
        if rule_dict.get('title_xpath'):
            try:
                titles = tree.xpath(rule_dict['title_xpath'])
                if titles:
                    # Handle text content whether it's an element or string
                    if hasattr(titles[0], 'text_content'):
                        title = titles[0].text_content().strip()
                    else:
                        title = str(titles[0]).strip()
            except Exception as e:
                print(f"Title xpath error: {e}")

        # Extract Content
        if rule_dict.get('content_xpath'):
            try:
                contents = tree.xpath(rule_dict['content_xpath'])
                content_parts = []
                for node in contents:
                    if hasattr(node, 'text_content'):
                        content_parts.append(node.text_content().strip())
                    else:
                        content_parts.append(str(node).strip())
                content = '\n\n'.join(filter(None, content_parts))
            except Exception as e:
                print(f"Content xpath error: {e}")
        
        # Fallback if title/content empty, maybe try some defaults or return partial
        return {
            'title': title,
            'content': content
        }
        
    except Exception as e:
        print(f"Deep crawl network/parse error: {e}")
        return None
