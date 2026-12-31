import unittest

from src.services import add_service


class ServiceTest(unittest.TestCase):
    def test_two_guests(self):
        self.assertEqual(add_service("Ăn sáng"), ["Ăn sáng"])
        self.assertEqual(add_service("Đưa đón"), ["Đưa đón"])
