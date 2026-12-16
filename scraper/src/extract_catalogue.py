
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://books.toscrape.com/"

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"


def extract_books():
    books = []

    for page_number in range(1, 4):
        cache_file = CACHE_DIR / f"catalogue-page-{page_number}.html"

        html = cache_file.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")

        # Construct the URL of the current catalogue page
        if page_number == 1:
            page_url = BASE_URL
        else:
            page_url = urljoin(
                BASE_URL,
                f"catalogue/page-{page_number}.html"
            )

        for book in soup.select("article.product_pod"):
            title_link = book.select_one("h3 a")

            title = title_link["title"]
            relative_url = title_link["href"]

            # Resolve the book URL relative to its catalogue page
            product_url = urljoin(page_url, relative_url)

            books.append({
                "title": title,
                "product_url": product_url,
                "source_page": page_number
            })

    return books


if __name__ == "__main__":
    books = extract_books()

    print("Total books extracted:", len(books))

    for book in books[19:22]:
        print(book)
