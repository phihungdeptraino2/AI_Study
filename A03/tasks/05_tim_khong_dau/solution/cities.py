"""Tìm thành phố theo tên khách gõ vào."""
import unicodedata

CITIES = ["Đà Nẵng", "Hà Nội", "Đà Lạt", "Hồ Chí Minh", "Huế"]


def plain(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d").replace("Đ", "d"))
    return "".join(c for c in s if not unicodedata.combining(c))


def find_cities(text: str) -> list[str]:
    """Tìm không phân biệt hoa thường và dấu tiếng Việt, tính cả chữ đ. Gõ "da" phải ra Đà Nẵng và Đà Lạt."""
    return [c for c in CITIES if plain(text) in plain(c)]
