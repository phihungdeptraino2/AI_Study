"""Nội dung email gửi khách."""
from datetime import date

from src.formatting import format_date, format_money


def confirm_email(guest: str, check_in: date, total: int) -> str:
    day = format_date(check_in)
    amount = format_money(total)
    return f"Chào {guest}, booking ngày {day} đã được xác nhận. Tổng tiền: {amount}."


def cancel_email(guest: str, check_in: date, refund: int) -> str:
    day = format_date(check_in)
    if refund == 0:
        return f"Chào {guest}, booking ngày {day} đã hủy, không hoàn tiền."
    amount = format_money(refund)
    return f"Chào {guest}, booking ngày {day} đã hủy. Hoàn lại: {amount}."
