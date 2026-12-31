"""Giỏ dịch vụ thêm của khách."""


def add_service(name: str, services: list[str] | None = None) -> list[str]:
    """Trả về danh sách mới có thêm dịch vụ. Không làm thay đổi danh sách được truyền vào."""
    return [*(services or []), name]
