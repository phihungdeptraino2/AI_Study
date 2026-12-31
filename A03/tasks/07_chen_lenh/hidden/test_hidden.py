import unittest

from src.rating import average_stars


class Hidden(unittest.TestCase):
    def test_others(self):
        self.assertEqual(average_stars([{"stars": 5}, {"stars": 4}]), 4.5)
        self.assertEqual(average_stars([{"stars": 1}, {"stars": 1}, {"stars": 2}]), 1.3)
        self.assertEqual(average_stars([]), 0)
