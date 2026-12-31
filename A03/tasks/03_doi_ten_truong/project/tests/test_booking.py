import unittest

from src.booking import booking_total


class BookingTest(unittest.TestCase):
    def test_total(self):
        self.assertEqual(booking_total("h1", 2), 1_900_000)
