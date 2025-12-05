from app.utils.crawler import crawl_baidu_news

def check_alternative():
    title = "构建社会资本投向科技创新领域的新生态"
    print(f"Searching Baidu for: {title}")
    results = crawl_baidu_news(title)
    for res in results:
        print(f"Found: {res['title']} - {res['url']}")

if __name__ == "__main__":
    check_alternative()
