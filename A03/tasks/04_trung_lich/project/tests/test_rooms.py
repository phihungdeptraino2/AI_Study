import unittest

from datetime import date

from src.rooms import is_free

BOOKED = [(date(2027, 1, 10), date(2027, 1, 15))]


class RoomTest(unittest.TestCase):
    def test_starts_before_and_ends_inside(self):
        self.assertFalse(is_free(BOOKED, date(2027, 1, 8), date(2027, 1, 12)))

    def test_new_guest_arrives_on_check_out_day(self):
        self.assertTrue(is_free(BOOKED, date(2027, 1, 15), date(2027, 1, 17)))

    def test_far_away(self):
        self.assertTrue(is_free(BOOKED, date(2027, 2, 1), date(2027, 2, 3)))
