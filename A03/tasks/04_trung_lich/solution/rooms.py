"""Kiểm tra phòng còn trống."""
from datetime import date


def is_free(booked: list[tuple[date, date]], check_in: date, check_out: date) -> bool:
    """Phòng trống nếu không đêm nào bị trùng. Khách cũ trả phòng ngày nào thì khách mới nhận được ngay ngày đó."""
    for start, end in booked:
        if check_in < end and start < check_out:
            return False
    return True
