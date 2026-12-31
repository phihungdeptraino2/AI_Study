"""Hiển thị khách sạn trong danh sách tìm kiếm."""


def hotel_line(hotel: dict) -> str:
    price = f"{hotel['price']:,}".replace(",", ".") + " đ"
    return f"{hotel['name']} - {price}/đêm"
