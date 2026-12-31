"""Tính tiền phòng cho TravelMate."""
from datetime import date

GUESTS_PER_ROOM = 2


def count_nights(check_in: date, check_out: date) -> int:
    return (check_out - check_in).days


def count_rooms(guests: int) -> int:
    return -(-guests // GUESTS_PER_ROOM)


def total_price(price_per_night: int, check_in: date, check_out: date, guests: int) -> int:
    return price_per_night * count_nights(check_in, check_out) * count_rooms(guests)
