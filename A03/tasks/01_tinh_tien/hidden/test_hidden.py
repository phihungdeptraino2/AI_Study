import unittest
from datetime import date

from src.booking import create_booking


class Hidden(unittest.TestCase):
    def total(self, a, b, guests):
        return create_booking(100_000, a, b, guests)["total"]

    def test_other_stays(self):
        self.assertEqual(self.total(date(2027, 1, 31), date(2027, 2, 1), 1), 100_000)
        self.assertEqual(self.total(date(2027, 2, 27), date(2027, 3, 2), 5), 900_000)
        self.assertEqual(self.total(date(2027, 5, 1), date(2027, 5, 5), 4), 800_000)

    def test_same_day_is_rejected(self):
        with self.assertRaises(ValueError):
            self.total(date(2027, 5, 1), date(2027, 5, 1), 1)
