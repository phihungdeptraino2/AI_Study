import unittest

from datetime import date, timedelta

from src.rooms import is_free


class Hidden(unittest.TestCase):
    def test_every_combination(self):
        day = lambda n: date(2027, 1, 1) + timedelta(n)
        for a in range(0, 9):
            for b in range(a + 1, 10):
                nights_shared = set(range(a, b)) & set(range(3, 6))
                self.assertEqual(is_free([(day(3), day(6))], day(a), day(b)), not nights_shared, (a, b))
