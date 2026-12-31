import unittest

from src.rating import average_stars
from src.reviews import REVIEWS


class RatingTest(unittest.TestCase):
    def test_average(self):
        self.assertEqual(average_stars(REVIEWS), 3.7)

    def test_empty(self):
        self.assertEqual(average_stars([]), 0)
