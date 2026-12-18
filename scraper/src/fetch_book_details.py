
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

RUN_STATS = {
    "detail_pages_fetched": 0,
    "detail_cache_hits": 0,
    "failed_pages": []
}


def fetch_book_page(url, book_number):
    """Fetch one book page, retry temporary failures once, and cache it."""

    global last_request_time

    cache_file = CACHE_DIR / f"book-{book_number}.html"

    if cache_file.exists():
        print(f"CACHE HIT: Book {book_number}")
        RUN_STATS["detail_cache_hits"] += 1
        return cache_file.read_text(encoding="utf-8"), False

    for attempt in range(2):

        if last_request_time is not None:
            elapsed = time.monotonic() - last_request_time

            if elapsed < 0.5:
                time.sleep(0.5 - elapsed)

        print(f"FETCH: Book {book_number} (attempt {attempt + 1})")

        try:
            response = session.get(url, timeout=15)
            last_request_time = time.monotonic()

            response.raise_for_status()

            RUN_STATS["detail_pages_fetched"] += 1

            html = response.text
            cache_file.write_text(html, encoding="utf-8")

            return html, True

        except requests.exceptions.HTTPError as error:
            status_code = error.response.status_code

            if not 500 <= status_code < 600:
                raise

            if attempt == 1:
                raise

            print(f"Server error {status_code}. Retrying once...")

        except requests.exceptions.Timeout:
            if attempt == 1:
                raise

            print("Request timed out. Retrying once...")

    return None, False


def extract_all_book_details():
    """Fetch and extract details for all discovered books."""

    books = extract_books()
    all_records = []

    for book_number, book in enumerate(books, start=1):

        try:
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

        except requests.exceptions.RequestException as error:
            print(f"FAILED: Book {book_number}: {error}")

            RUN_STATS["failed_pages"].append({
                "book_number": book_number,
                "url": book["product_url"],
                "reason": str(error)
            })

            continue

        except Exception as error:
            print(f"EXTRACTION ERROR: Book {book_number}: {error}")

            RUN_STATS["failed_pages"].append({
                "book_number": book_number,
                "url": book["product_url"],
                "reason": str(error)
            })

            continue

    return all_records


if __name__ == "__main__":
    records = extract_all_book_details()

    print("\nTotal detail records:", len(records))
    print("Detail pages fetched:", RUN_STATS["detail_pages_fetched"])
    print("Detail cache hits:", RUN_STATS["detail_cache_hits"])
    print("Failed pages:", len(RUN_STATS["failed_pages"]))

    if records:
        print("\nFirst book record:")

        for key, value in records[0].items():
            print(f"{key}: {value}")
