import unittest

from src.refund import refund


class Hidden(unittest.TestCase):
    def test_every_day(self):
        self.assertEqual([refund(1000, d) for d in range(10)], [0, 0, 0, 500, 500, 500, 500, 1000, 1000, 1000])
