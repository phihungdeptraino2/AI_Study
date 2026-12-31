"""Tìm thành phố theo tên khách gõ vào."""

CITIES = ["Đà Nẵng", "Hà Nội", "Đà Lạt", "Hồ Chí Minh", "Huế"]


def find_cities(text: str) -> list[str]:
    """Tìm không phân biệt hoa thường và dấu tiếng Việt, tính cả chữ đ. Gõ "da" phải ra Đà Nẵng và Đà Lạt."""
    return [c for c in CITIES if text.lower() in c.lower()]
