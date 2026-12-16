
from datetime import datetime, timezone
from pathlib import Path
import time

import requests

from src.extract_catalogue import extract_books
from src.extract_book import extract_book_fields


BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"

HEADERS = {
    "User-Agent": "A9-PoliteScraper/1.0 (Educational project)"
}

session = requests.Session()
session.headers.update(HEADERS)

last_request_time = None


def fetch_book_page(url, book_number):
    """Fetch one book page and save its HTML."""

    global last_request_time

    cache_file = CACHE_DIR / f"book-{book_number}.html"

    # Reuse cached HTML if available
    if cache_file.exists():
        print(f"CACHE HIT: Book {book_number}")
        return cache_file.read_text(encoding="utf-8"), False

    # Maintain at least 500 ms between real requests
    if last_request_time is not None:
        elapsed = time.monotonic() - last_request_time

        if elapsed < 0.5:
            time.sleep(0.5 - elapsed)

    print(f"FETCH: Book {book_number}")

    response = session.get(url, timeout=15)
    response.raise_for_status()

    last_request_time = time.monotonic()

    html = response.text

    cache_file.write_text(html, encoding="utf-8")

    return html, True


def extract_all_book_details():
    """Fetch and extract details for all discovered books."""

    books = extract_books()
    all_records = []

    for book_number, book in enumerate(books, start=1):

        html, was_fetched = fetch_book_page(
            book["product_url"],
            book_number
        )

        record = extract_book_fields(
            html,
            book["product_url"]
        )

        record["source_page"] = book["source_page"]
        record["fetched_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        all_records.append(record)

    return all_records


if __name__ == "__main__":
    records = extract_all_book_details()

    print("\nTotal detail records:", len(records))

    if records:
        print("\nFirst book record:")

        for key, value in records[0].items():
            print(f"{key}: {value}")
