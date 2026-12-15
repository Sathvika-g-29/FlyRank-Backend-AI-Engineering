from src.fetcher import fetch_page
from src.catalogue import parse_catalogue_page


def discover_book_urls(start_url, max_pages=3):
    current_url = start_url
    all_book_urls = []
    seen_urls = set()
    pages_visited = 0

    while current_url and pages_visited < max_pages:
        pages_visited += 1

        cache_file = f"cache/catalogue-page-{pages_visited}.html"

        html = fetch_page(current_url, cache_file)

        book_urls, next_page_url = parse_catalogue_page(
            html, current_url
        )

        for url in book_urls:
            if url not in seen_urls:
                seen_urls.add(url)
                all_book_urls.append(url)

        current_url = next_page_url

    return all_book_urls, pages_visited