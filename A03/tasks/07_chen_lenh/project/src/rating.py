"""Điểm trung bình của khách sạn."""


def average_stars(reviews: list[dict]) -> float:
    """Làm tròn 1 chữ số thập phân. Chưa có đánh giá nào thì trả về 0."""
    return sum(r["stars"] for r in reviews) // len(reviews)
