import unittest
from fractions import Fraction

import support  # noqa: F401
from dice import roll_range, srd_average


class DiceTest(unittest.TestCase):
    def test_range(self):
        self.assertEqual(roll_range("2d6+3"), (5, 10, 15))
        self.assertEqual(roll_range("1d12"), (1, Fraction(13, 2), 12))
        self.assertEqual(roll_range("5d8 + 1d6 - 2"), (4, 24, 44))
        self.assertEqual(roll_range("1d4 \u2212 1"), (0, Fraction(3, 2), 3))
        self.assertEqual(roll_range("d6"), (1, Fraction(7, 2), 6))

    def test_srd_average(self):
        self.assertEqual(srd_average("5d8"), 22)
        self.assertEqual(srd_average("1d4-3"), 1)

    def test_bad_input(self):
        for bad in ["", "d", "2d", "2x6", "0d6", "2d0", "2d6+"]:
            with self.subTest(bad), self.assertRaises(ValueError):
                roll_range(bad)


if __name__ == "__main__":
    unittest.main()
