
import json
from pathlib import Path

from pydantic import ValidationError

from src.fetch_book_details import extract_all_book_details
from src.models import Book
from src.normalize import normalize_price


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"


def validate_books():
    OUTPUT_DIR.mkdir(exist_ok=True)

    records = extract_all_book_details()

    valid_books = []
    invalid_books = []

    for record in records:
        try:
            record["price_gbp"] = normalize_price(
                record["price_text"]
            )

            book = Book(**record)
            valid_books.append(book.model_dump(mode="json"))

        except (ValueError, ValidationError) as error:
            invalid_books.append({
                "record": record,
                "reason": str(error)
            })

    books_file = OUTPUT_DIR / "books.json"
    errors_file = OUTPUT_DIR / "errors.json"

    books_file.write_text(
        json.dumps(valid_books, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    errors_file.write_text(
        json.dumps(invalid_books, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Valid books:", len(valid_books))
    print("Invalid books:", len(invalid_books))


if __name__ == "__main__":
    validate_books()
