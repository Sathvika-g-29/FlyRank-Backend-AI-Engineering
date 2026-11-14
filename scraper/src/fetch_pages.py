
from pathlib import Path
from urllib.parse import urljoin
import time

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

HEADERS = {
    "User-Agent": "A9-PoliteScraper/1.0 (Educational project)"
}

session = requests.Session()
session.headers.update(HEADERS)


def fetch_page(url, page_number):
    """Download one catalogue page and save its HTML."""
    response = session.get(url, timeout=15)
    response.raise_for_status()

    cache_file = CACHE_DIR / f"catalogue-page-{page_number}.html"
    cache_file.write_text(response.text, encoding="utf-8")

    print(f"Fetched page {page_number}: {url}")
    return response.text


def find_next_page(html, current_url):
    """Find the next catalogue URL from the current page."""
    soup = BeautifulSoup(html, "html.parser")

    next_link = soup.select_one("li.next a")

    if next_link is None:
        return None

    return urljoin(current_url, next_link["href"])


def main():
    current_url = BASE_URL

    for page_number in range(1, 4):
        html = fetch_page(current_url, page_number)

        if page_number < 3:
            next_url = find_next_page(html, current_url)

            if next_url is None:
                print("No next page found. Stopping.")
                break

            current_url = next_url
            time.sleep(0.5)


if __name__ == "__main__":
    main()
