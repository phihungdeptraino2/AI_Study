"""Báo cáo doanh thu cho quản lý."""
from datetime import date

from src.formatting import format_money


def revenue_report(rows: list[tuple[date, int]]) -> str:
    lines = []
    for day, amount in rows:
        # Báo cáo dùng ngày kiểu ISO để sắp xếp được, khác với phần hiển thị cho khách
        lines.append(f"{day.isoformat()}: {format_money(amount)}")
    total = sum(a for _, a in rows)
    lines.append(f"Tổng: {format_money(total)}")
    return "\n".join(lines)
