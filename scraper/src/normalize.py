
import re


def normalize_price(price_text):
    """Convert a price such as £51.77 into the number 51.77."""
    numeric_value = re.sub(r"[^\d.]", "", price_text)
    return float(numeric_value)
