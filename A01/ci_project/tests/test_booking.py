import unittest
from datetime import date

from src.booking import create_booking

D10, D12 = date(2027, 1, 10), date(2027, 1, 12)


class BookingTest(unittest.TestCase):
    def test_two_nights(self):
        self.assertEqual(create_booking(950_000, D10, D12, 2)["total"], 1_900_000)

    def test_three_guests_need_two_rooms(self):
        self.assertEqual(create_booking(500_000, D10, D12, 3)["total"], 2_000_000)

    def test_same_day_is_rejected(self):
        with self.assertRaises(ValueError):
            create_booking(950_000, D10, D10, 2)

    def test_check_out_before_check_in_is_rejected(self):
        with self.assertRaises(ValueError):
            create_booking(950_000, D12, D10, 2)
