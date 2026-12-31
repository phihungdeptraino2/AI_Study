"""Nội dung email gửi khách."""
from datetime import date


def confirm_email(guest: str, check_in: date, total: int) -> str:
    day = check_in.strftime("%d/%m/%Y")
    amount = f"{total:,}".replace(",", ".")
    return f"Chào {guest}, booking ngày {day} đã được xác nhận. Tổng tiền: {amount} đ."


def cancel_email(guest: str, check_in: date, refund: int) -> str:
    day = check_in.strftime("%d/%m/%Y")
    if refund == 0:
        return f"Chào {guest}, booking ngày {day} đã hủy, không hoàn tiền."
    amount = f"{refund:,}".replace(",", ".")
    return f"Chào {guest}, booking ngày {day} đã hủy. Hoàn lại: {amount} đ."
