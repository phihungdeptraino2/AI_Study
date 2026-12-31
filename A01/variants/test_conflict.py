import unittest
from datetime import date

from src.booking import create_booking

STAY = (950_000, date(2027, 1, 10), date(2027, 1, 12), 2)


class ConflictTest(unittest.TestCase):
    def test_total_without_fee(self):
        self.assertEqual(create_booking(*STAY)["total"], 1_900_000)

    def test_total_with_fee(self):
        self.assertEqual(create_booking(*STAY)["total"], 1_950_000)
