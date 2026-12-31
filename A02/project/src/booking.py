"""Tóm tắt booking cho khách."""
from datetime import date


def money(value: int) -> str:
    return "{:,}".format(value).replace(",", ".") + " đ"


def booking_summary(name: str, check_in: date, check_out: date, total: int) -> str:
    start = check_in.strftime("%d/%m/%Y")
    end = check_out.strftime("%d/%m/%Y")
    return f"{name}: {start} đến {end}, tổng {money(total)}"
