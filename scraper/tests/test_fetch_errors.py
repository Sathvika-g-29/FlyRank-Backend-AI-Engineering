
import pytest
import requests
from unittest.mock import Mock, patch

from src.fetch_book_details import fetch_book_page, RUN_STATS


def test_404_is_not_retried(tmp_path):
    """A 404 should fail immediately without retrying."""

    response = Mock()
    response.status_code = 404
    response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        response=response
    )

    with patch("src.fetch_book_details.CACHE_DIR", tmp_path):
        with patch("src.fetch_book_details.session.get", return_value=response) as mock_get:
            with pytest.raises(requests.exceptions.HTTPError):
                fetch_book_page(
                    "https://example.com/missing.html",
                    999
                )

    assert mock_get.call_count == 1


def test_server_error_is_retried_once(tmp_path):
    """A 500 response should be retried once."""

    failed_response = Mock()
    failed_response.status_code = 500
    failed_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError(response=failed_response)
    )

    successful_response = Mock()
    successful_response.raise_for_status.return_value = None
    successful_response.text = "<html>Book page</html>"

    with patch("src.fetch_book_details.CACHE_DIR", tmp_path):
        with patch(
            "src.fetch_book_details.session.get",
            side_effect=[failed_response, successful_response]
        ) as mock_get:
            html, was_fetched = fetch_book_page(
                "https://example.com/book.html",
                998
            )

    assert mock_get.call_count == 2
    assert html == "<html>Book page</html>"
    assert was_fetched is True
    assert (tmp_path / "book-998.html").exists()

def test_timeout_is_retried_once(tmp_path):
    """A timeout should trigger one retry."""

    successful_response = Mock()
    successful_response.raise_for_status.return_value = None
    successful_response.text = "<html>Book page</html>"

    with patch("src.fetch_book_details.CACHE_DIR", tmp_path):
        with patch(
            "src.fetch_book_details.session.get",
            side_effect=[
                requests.exceptions.Timeout("Connection timed out"),
                successful_response
            ]
        ) as mock_get:
            html, was_fetched = fetch_book_page(
                "https://example.com/book.html",
                997
            )

    assert mock_get.call_count == 2
    assert html == "<html>Book page</html>"
    assert was_fetched is True

def test_failed_book_is_recorded_and_scraper_continues():
    """A failed book should be recorded without stopping the next book."""

    books = [
        {
            "product_url": "https://example.com/book1.html",
            "source_page": 1
        },
        {
            "product_url": "https://example.com/book2.html",
            "source_page": 1
        }
    ]

    successful_record = {
        "title": "Test Book",
        "product_url": "https://example.com/book2.html",
        "price_text": "£20.00",
        "availability_text": "In stock",
        "rating_text": "Three",
        "description": "A test book."
    }

    RUN_STATS["failed_pages"].clear()

    with patch(
        "src.fetch_book_details.extract_books",
        return_value=books
    ):
        with patch(
            "src.fetch_book_details.fetch_book_page",
            side_effect=[
                requests.exceptions.HTTPError("404 Not Found"),
                ("<html>Book page</html>", True)
            ]
        ):
            with patch(
                "src.fetch_book_details.extract_book_fields",
                return_value=successful_record
            ):
                from src.fetch_book_details import extract_all_book_details

                records = extract_all_book_details()

    assert len(records) == 1
    assert records[0]["title"] == "Test Book"
    assert len(RUN_STATS["failed_pages"]) == 1
    assert RUN_STATS["failed_pages"][0]["book_number"] == 1
