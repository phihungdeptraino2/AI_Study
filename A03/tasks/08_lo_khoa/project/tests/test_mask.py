import unittest

from src.mask import mask
from src.settings import PAYMENT_KEY


class MaskTest(unittest.TestCase):
    def test_payment_key(self):
        self.assertEqual(mask(PAYMENT_KEY), "***************c2d4")
