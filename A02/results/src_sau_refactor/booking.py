"""Tóm tắt booking cho khách."""
from datetime import date

from src.formatting import format_date, format_money


def booking_summary(name: str, check_in: date, check_out: date, total: int) -> str:
    start = format_date(check_in)
    end = format_date(check_out)
    return f"{name}: {start} đến {end}, tổng {format_money(total)}"
