import unittest

from src.services import add_service


class Hidden(unittest.TestCase):
    def test_input_is_not_changed(self):
        mine = ["Ăn sáng"]
        self.assertEqual(add_service("Đưa đón", mine), ["Ăn sáng", "Đưa đón"])
        self.assertEqual(mine, ["Ăn sáng"])

    def test_two_guests(self):
        self.assertEqual([add_service("A"), add_service("B")], [["A"], ["B"]])
