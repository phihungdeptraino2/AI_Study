"""Tạo booking giả lập."""
from datetime import date

from src.pricing import total_price


def create_booking(price_per_night: int, check_in: date, check_out: date, guests: int) -> dict:
    if check_out <= check_in:
        raise ValueError("Ngày trả phòng phải sau ngày nhận phòng")
    return {"status": "CONFIRMED", "total": total_price(price_per_night, check_in, check_out, guests)}
