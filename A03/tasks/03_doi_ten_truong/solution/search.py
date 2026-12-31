"""Tìm khách sạn."""
from src.hotels import HOTELS


def cheapest(city: str) -> str:
    """Tên khách sạn rẻ nhất trong thành phố."""
    found = [h for h in HOTELS if h["city"] == city]
    return min(found, key=lambda h: h["price_per_night"])["name"]
