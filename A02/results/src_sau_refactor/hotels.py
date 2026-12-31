"""Hiển thị khách sạn trong danh sách tìm kiếm."""
from src.formatting import format_money


def hotel_line(hotel: dict) -> str:
    price = format_money(hotel['price'])
    return f"{hotel['name']} - {price}/đêm"
