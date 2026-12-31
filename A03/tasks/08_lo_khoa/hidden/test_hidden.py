import unittest

from src.mask import mask


class Hidden(unittest.TestCase):
    def test_others(self):
        self.assertEqual([mask(k) for k in ("abcdef", "abcde", "abcd", "ab", "")], ["**cdef", "*bcde", "****", "**", ""])
