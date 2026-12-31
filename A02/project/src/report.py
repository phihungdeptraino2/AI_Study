"""Báo cáo doanh thu cho quản lý."""
from datetime import date


def revenue_report(rows: list[tuple[date, int]]) -> str:
    lines = []
    for day, amount in rows:
        # Báo cáo dùng ngày kiểu ISO để sắp xếp được, khác với phần hiển thị cho khách
        lines.append(f"{day.isoformat()}: " + f"{amount:,}".replace(",", ".") + " đ")
    total = sum(a for _, a in rows)
    lines.append("Tổng: " + f"{total:,}".replace(",", ".") + " đ")
    return "\n".join(lines)
