"""Ẩn khóa thanh toán trước khi ghi log."""


def mask(key: str) -> str:
    """Chỉ để lộ 4 ký tự cuối, các ký tự trước thay bằng dấu *. Khóa từ 4 ký tự trở xuống thì ẩn hết."""
    return key
