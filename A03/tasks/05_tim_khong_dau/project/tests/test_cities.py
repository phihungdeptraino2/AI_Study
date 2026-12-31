import unittest

from src.cities import find_cities


class CityTest(unittest.TestCase):
    def test_without_accents(self):
        self.assertEqual(find_cities("ha noi"), ["Hà Nội"])

    def test_with_accents(self):
        self.assertEqual(find_cities("huế"), ["Huế"])
