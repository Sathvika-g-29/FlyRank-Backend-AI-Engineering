from bs4 import BeautifulSoup
from urllib.parse import urljoin


def parse_catalogue_page(html, page_url):
    soup = BeautifulSoup(html, "html.parser")

    book_urls = []

    for link in soup.select("article.product_pod h3 a"):
        href = link.get("href")

        if href:
            book_urls.append(urljoin(page_url, href))

    next_link = soup.select_one("li.next a")

    if next_link:
        next_page_url = urljoin(page_url, next_link.get("href"))
    else:
        next_page_url = None

    return book_urls, next_page_url