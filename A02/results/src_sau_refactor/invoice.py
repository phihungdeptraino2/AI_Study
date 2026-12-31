"""Dòng hóa đơn và tổng tiền."""
from datetime import date

from src.formatting import format_date, format_money


def invoice(items: list[tuple[str, int]], issued: date, discount: int = 0) -> str:
    lines = [f"Hóa đơn ngày {format_date(issued)}"]
    lines += [f"{label}: {format_money(price)}" for label, price in items]
    if discount:
        lines.append(f"Giảm giá: {format_money(-discount)}")
    lines.append(f"Tổng: {format_money(sum(p for _, p in items) - discount)}")
    return "\n".join(lines)
