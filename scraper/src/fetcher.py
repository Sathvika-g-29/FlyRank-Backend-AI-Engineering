import requests
from pathlib import Path


HEADERS = {
    "User-Agent": "FlyRankInternshipA9/1.0"
}


def fetch_page(url, cache_file):
    cache_path = Path(cache_file)

    # Check whether the page is already saved
    if cache_path.exists():
        print("CACHE HIT:", cache_path)
        return cache_path.read_text(encoding="utf-8")

    # Otherwise, download it
    print("FETCH:", url)

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=10
    )

    response.raise_for_status()

    html = response.text

    # Save downloaded HTML
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(html, encoding="utf-8")

    return html