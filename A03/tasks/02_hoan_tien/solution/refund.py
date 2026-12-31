"""Hoàn tiền khi khách hủy booking."""


def refund(total: int, days_before: int) -> int:
    """Hủy trước ít nhất 7 ngày: hoàn 100%. Trước ít nhất 3 ngày: hoàn 50%. Còn lại: không hoàn."""
    if days_before >= 7:
        return total
    if days_before >= 3:
        return total // 2
    return 0
