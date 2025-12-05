import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def probe_detail():
    docid = "1971502862070657025"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://xszg-pc.app.xinhuanet.com/",
        "Content-Type": "application/json"
    }

    endpoints = [
        f"https://xszg-pc.app.xinhuanet.com/api/work/origin/detail?id={docid}",
        f"https://xszg-pc.app.xinhuanet.com/api/work/detail?id={docid}",
        f"https://xszg-pc.app.xinhuanet.com/api/article/detail?id={docid}",
        f"https://xszg-pc.app.xinhuanet.com/api/v1/article/{docid}",
        f"https://xszg-pc.app.xinhuanet.com/api/home/detail/{docid}",
    ]

    for url in endpoints:
        print(f"Probing GET {url}...")
        try:
            resp = requests.get(url, headers=headers, timeout=5, verify=False)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                print(resp.text[:200])
        except Exception as e:
            print(f"Error: {e}")
            
    # Try POST
    post_endpoints = [
        "https://xszg-pc.app.xinhuanet.com/api/work/detail",
        "https://xszg-pc.app.xinhuanet.com/api/article/detail",
    ]
    
    data = {"docid": docid, "id": docid}
    
    for url in post_endpoints:
        print(f"Probing POST {url} with {data}...")
        try:
            resp = requests.post(url, json=data, headers=headers, timeout=5, verify=False)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                print(resp.text[:200])
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    probe_detail()
