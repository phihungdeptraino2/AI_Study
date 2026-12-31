"""Tính tiền booking."""
from src.hotels import HOTELS


def booking_total(hotel_id: str, nights: int) -> int:
    hotel = next(h for h in HOTELS if h["id"] == hotel_id)
    return hotel["price_per_night"] * nights
