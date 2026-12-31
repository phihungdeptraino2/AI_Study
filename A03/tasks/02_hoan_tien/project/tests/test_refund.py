import unittest

from src.refund import refund


class RefundTest(unittest.TestCase):
    def test_exactly_seven_days(self):
        self.assertEqual(refund(1_000_000, 7), 1_000_000)

    def test_long_before(self):
        self.assertEqual(refund(1_000_000, 10), 1_000_000)

    def test_last_minute(self):
        self.assertEqual(refund(1_000_000, 1), 0)
