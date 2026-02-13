import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

#STARTING_URL = "https://documentation.sas.com/doc/en/webeditorag/latest/titlepage.htm"
STARTING_URL = "https://documentation.sas.com/doc/en/wrscdc/4.4/citug/titlepage.htm"
visited_urls = set()
master_urls = set()
queue = [STARTING_URL]


def fetch_links(url):
    links = set()
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/121.0.0.0 Safari/537.36"
        )
    }

    try:
        #response = requests.get(url, timeout=15)
        response = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
        response.raise_for_status()
        print('----------------')
        print(response.text)
        print('----------------')
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for a in soup.find_all("a", href=True):
            href = a["href"]

            # ✅ KEY FIX: simple and correct
            if "/doc/" in href:
                absolute_url = urljoin(url, href)
                absolute_url = absolute_url.split("#")[0]
                links.add(absolute_url)

    except Exception as e:
        print(f"[ERROR] {url} -> {e}")

    return links


while queue:
    current_url = queue.pop(0)

    if current_url in visited_urls:
        continue

    print(f"[CRAWLING] {current_url}")
    visited_urls.add(current_url)
    master_urls.add(current_url)

    new_links = fetch_links(current_url)
    print(f"  ↳ Found {len(new_links)} links")

    for link in new_links:
        if link not in visited_urls:
            queue.append(link)

print("\n==============================")
print(f"Total Unique URLs Collected: {len(master_urls)}")
print("==============================\n")

for url in sorted(master_urls):
    print(url)
