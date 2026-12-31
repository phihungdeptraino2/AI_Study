import unittest

from src.booking import booking_total
from src.search import cheapest


class Hidden(unittest.TestCase):
    def test_other_hotel(self):
        self.assertEqual(booking_total("h2", 3), 2_100_000)

    def test_search_also_works(self):
        self.assertEqual(cheapest("Đà Nẵng"), "Sông Hàn")
