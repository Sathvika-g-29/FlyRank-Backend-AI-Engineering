
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from pydantic import ValidationError

from src.fetch_book_details import (
    extract_all_book_details,
    RUN_STATS
)
from src.models import Book
from src.normalize import normalize_price


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"


def validate_books():
    OUTPUT_DIR.mkdir(exist_ok=True)

    start_time = time.monotonic()
    started_at = datetime.now(timezone.utc).isoformat()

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

    duration = round(time.monotonic() - start_time, 2)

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

    report = {
        "started_at": started_at,
        "duration_seconds": duration,
        "catalogue_pages_processed": len({
    record["source_page"] for record in records
}),
        "detail_pages_fetched": RUN_STATS["detail_pages_fetched"],
        "detail_cache_hits": RUN_STATS["detail_cache_hits"],
        "valid_records": len(valid_books),
        "invalid_records": len(invalid_books),
        "failed_pages": RUN_STATS["failed_pages"]
    }

    report_file = OUTPUT_DIR / "run-report.json"

    report_file.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\nRun completed")
    print("Valid books:", len(valid_books))
    print("Invalid books:", len(invalid_books))
    print("Failed pages:", len(RUN_STATS["failed_pages"]))
    print("Duration:", duration, "seconds")
    print("Report saved:", report_file)


if __name__ == "__main__":
    validate_books()
