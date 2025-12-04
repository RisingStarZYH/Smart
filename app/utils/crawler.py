import requests
from bs4 import BeautifulSoup
import time
import random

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
            
            # Get title text (removing hidden labels if any, though get_text usually handles it well)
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
                 source_span = content_div.find('span', class_='c-color-gray')
                 if source_span and 'c-gap-right' not in source_span.get('class', []): # Avoid time span which also has c-color-gray sometimes
                     item['source'] = source_span.get_text(strip=True)
                 else:
                     # Check for source-link class
                     source_link = content_div.find('a', class_=lambda x: x and 'source-link' in x)
                     if source_link:
                         item['source'] = source_link.get_text(strip=True)
                     else:
                         item['source'] = '未知来源'

            # Clean up source if it contains extra spaces or newlines
            if item.get('source'):
                item['source'] = item['source'].strip()

            # 5. Time (Optional)
            time_span = content_div.find('span', attrs={'aria-label': lambda x: x and x.startswith('发布于')})
            if time_span:
                item['time'] = time_span.get_text(strip=True)
            else:
                # Fallback time finding (usually first gray span)
                gray_spans = content_div.find_all('span', class_='c-color-gray2')
                if gray_spans:
                    item['time'] = gray_spans[0].get_text(strip=True)
            
            results.append(item)
            
        return results

    except Exception as e:
        print(f"Error crawling Baidu News: {e}")
        return []

if __name__ == "__main__":
    # Test the function
    print("Testing crawler with keyword '西昌'...")
    data = crawl_baidu_news("西昌")
    print(f"Found {len(data)} results.")
    for i, item in enumerate(data):
        print(f"[{i+1}] Title: {item.get('title')}")
        print(f"    Source: {item.get('source')}")
        print(f"    Time: {item.get('time')}")
        print(f"    Summary: {item.get('summary')[:50]}...")
        print(f"    Cover: {item.get('cover')}")
        print("-" * 40)
