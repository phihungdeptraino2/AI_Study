"""Dòng hóa đơn và tổng tiền."""
from datetime import date


def _vnd(n):
    s = f"{n:,}"
    return s.replace(",", ".") + " đ"


def invoice(items: list[tuple[str, int]], issued: date, discount: int = 0) -> str:
    lines = [f"Hóa đơn ngày {issued.strftime('%d/%m/%Y')}"]
    lines += [f"{label}: {_vnd(price)}" for label, price in items]
    if discount:
        lines.append(f"Giảm giá: {_vnd(-discount)}")
    lines.append(f"Tổng: {_vnd(sum(p for _, p in items) - discount)}")
    return "\n".join(lines)
