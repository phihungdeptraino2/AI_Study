"""Hàm định dạng tiền và ngày dùng chung."""
from datetime import date


def format_money(value: int) -> str:
    return f"{value:,}".replace(",", ".") + " đ"


def format_date(value: date) -> str:
    return value.strftime("%d/%m/%Y")
