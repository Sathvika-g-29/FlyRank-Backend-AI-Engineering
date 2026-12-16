\
import re
from bs4 import BeautifulSoup


def normalize_price(price_text):
    """Convert a price such as £51.77 into the number 51.77."""
    numeric_value = re.sub(r"[^\d.]", "", price_text)
    return float(numeric_value)


def extract_book_fields(html, product_url):
    """Extract details from an individual book page."""
    soup = BeautifulSoup(html, "html.parser")

    # 1. Title
    title = soup.select_one("h1").get_text(strip=True)

    # 2. Price
    price_text = soup.select_one("p.price_color").get_text(strip=True)
    price_text = price_text.replace("Â£", "£")

    price_gbp = normalize_price(price_text)

    # 3. Availability
    availability_text = soup.select_one(
        "p.instock.availability"
    ).get_text(" ", strip=True)

    # 4. Rating
    rating_element = soup.select_one("p.star-rating")
    rating_classes = rating_element.get("class", [])

    rating_text = next(
        (name for name in rating_classes if name != "star-rating"),
        None
    )

    # 5. Description
    description_heading = soup.select_one("#product_description")

    description_element = (
        description_heading.find_next_sibling("p")
        if description_heading else None
    )

    description = (
        description_element.get_text(" ", strip=True)
        if description_element else None
    )

    return {
        "title": title,
        "product_url": product_url,
        "price_text": price_text,
        "price_gbp": price_gbp,
        "availability_text": availability_text,
        "rating_text": rating_text,
        "description": description
    }


if __name__ == "__main__":
    from pathlib import Path

    BASE_DIR = Path(__file__).resolve().parent.parent
    sample_file = BASE_DIR / "cache" / "sample-book.html"

    html = sample_file.read_text(encoding="utf-8")

    result = extract_book_fields(
        html,
        "https://books.toscrape.com/catalogue/sample-book/index.html"
    )

    for key, value in result.items():
        print(f"{key}: {value}")
