import requests
import time
from pathlib import Path


HEADERS = {
    "User-Agent": "FlyRankInternshipA9/1.0"
}

_last_request_time = None


def fetch_page(url, cache_file):
    global _last_request_time

    cache_path = Path(cache_file)

    # Use cached HTML when available
    if cache_path.exists():
        print("CACHE HIT:", cache_path)
        return cache_path.read_text(encoding="utf-8")

    # Maintain at least 500 ms between real requests
    if _last_request_time is not None:
        elapsed = time.monotonic() - _last_request_time

        if elapsed < 0.5:
            time.sleep(0.5 - elapsed)

    print("FETCH:", url)

    _last_request_time = time.monotonic()

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=10
    )

    response.raise_for_status()

    html = response.text

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(html, encoding="utf-8")

    return html