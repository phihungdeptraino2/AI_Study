import unittest

from src.cities import find_cities


class Hidden(unittest.TestCase):
    def test_letter_d(self):
        self.assertEqual(find_cities("da"), ["Đà Nẵng", "Đà Lạt"])
        self.assertEqual(find_cities("ĐÀ LẠT"), ["Đà Lạt"])
        self.assertEqual(find_cities("DA NANG"), ["Đà Nẵng"])

    def test_others(self):
        self.assertEqual(find_cities("ho chi"), ["Hồ Chí Minh"])
        self.assertEqual(find_cities("paris"), [])
