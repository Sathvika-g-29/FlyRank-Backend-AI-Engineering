
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"

file_path = CACHE_DIR / "sample-book.html"

if not file_path.exists():
    print("Cached HTML file not found.")
else:
    html = file_path.read_text(encoding="utf-8")

    print("Cached file:", file_path)
    print("Characters:", len(html))
    print("Contains correct pound symbol:", "£51.77" in html)
    print("Contains incorrect pound symbol:", "Â£51.77" in html)
