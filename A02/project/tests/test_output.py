"""Giữ nguyên từng chữ mà người dùng nhìn thấy."""
import unittest
from datetime import date

from src.booking import booking_summary
from src.email import cancel_email, confirm_email
from src.hotels import hotel_line
from src.invoice import invoice
from src.report import revenue_report

D = date(2027, 1, 5)


class OutputTest(unittest.TestCase):
    def test_hotel(self):
        self.assertEqual(hotel_line({"name": "Biển Xanh", "price": 950000}), "Biển Xanh - 950.000 đ/đêm")

    def test_booking(self):
        self.assertEqual(booking_summary("An", D, date(2027, 1, 7), 1900000), "An: 05/01/2027 đến 07/01/2027, tổng 1.900.000 đ")

    def test_invoice(self):
        self.assertEqual(invoice([("Phòng", 1900000), ("Ăn sáng", 200000)], D, 50000),
                         "Hóa đơn ngày 05/01/2027\nPhòng: 1.900.000 đ\nĂn sáng: 200.000 đ\nGiảm giá: -50.000 đ\nTổng: 2.050.000 đ")

    def test_emails(self):
        self.assertEqual(confirm_email("An", D, 1900000), "Chào An, booking ngày 05/01/2027 đã được xác nhận. Tổng tiền: 1.900.000 đ.")
        self.assertEqual(cancel_email("An", D, 950000), "Chào An, booking ngày 05/01/2027 đã hủy. Hoàn lại: 950.000 đ.")
        self.assertEqual(cancel_email("An", D, 0), "Chào An, booking ngày 05/01/2027 đã hủy, không hoàn tiền.")

    def test_report(self):
        self.assertEqual(revenue_report([(D, 1900000), (date(2027, 1, 6), 0)]), "2027-01-05: 1.900.000 đ\n2027-01-06: 0 đ\nTổng: 1.900.000 đ")
