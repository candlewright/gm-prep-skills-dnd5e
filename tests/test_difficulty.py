import unittest
from fractions import Fraction

import support  # noqa: F401
from difficulty import Entry, budget_2014, budget_2024, check_party, rate_2014, rate_2024
from srd_monsters import XP_BY_CR


def n(count, cr, xp=None):
    name = "CR {}".format(cr)
    return Entry(name, count, cr, XP_BY_CR[cr] if xp is None else xp, 10, name)


def r14(party, *entries):
    return rate_2014(party, entries)


def r24(party, *entries):
    return rate_2024(party, entries)


class DifficultyTest(unittest.TestCase):
    def test_2024_srd_examples(self):
        self.assertEqual(budget_2024([1] * 4)["low"], 200)
        self.assertEqual(budget_2024([3] * 5)["moderate"], 1125)
        self.assertEqual(budget_2024([15] * 6)["high"], 46800)
        self.assertEqual(r24([3] * 5, n(2, "2"), n(9, "1/8"))["rating"], "Moderate")  # exactly 1,125

    def test_2024_budgets_are_ceilings(self):
        for count, rating in [(8, "Low"), (9, "Moderate"), (16, "High"), (17, "Above High")]:
            self.assertEqual(r24([1] * 4, n(count, "1/8"))["rating"], rating)

    def test_2024_mixed_levels_add_up(self):
        self.assertEqual(budget_2024([3, 3, 3, 4]), {"low": 700, "moderate": 1050, "high": 1700})

    def test_2024_notes(self):
        self.assertEqual(r24([4] * 4, n(8, "1/4"))["notes"], [])
        self.assertIn("two creatures per character", " ".join(r24([4] * 4, n(9, "1/4"))["notes"]))
        self.assertIn("higher than the party's level", " ".join(r24([4] * 4, n(1, "5"))["notes"]))
        four_blocks = [n(1, cr) for cr in ("1/8", "1/4", "1/2", "1")]
        self.assertIn("stat blocks", " ".join(r24([4] * 4, *four_blocks)["notes"]))

    def test_2014_cutoffs(self):  # total level 12, above the low-level rules
        sevenths = n(7, "1/8")
        cases = [([n(1, "1/2"), n(1, "1/4"), n(1, "1/8")], "Below Easy"),
                 ([n(1, "1")], "Easy"), ([n(2, "1"), sevenths], "Easy"),
                 ([n(1, "3")], "Medium"), ([n(4, "1"), sevenths], "Medium"),
                 ([n(1, "5")], "Hard"), ([n(6, "1"), sevenths], "Hard"),
                 ([n(1, "7")], "Deadly"), ([n(11, "1"), sevenths], "Deadly"),
                 ([n(1, "12")], "Impossible")]
        for entries, rating in cases:
            self.assertEqual(r14([12], *entries)["rating"], rating)

    def test_2014_budget(self):
        b = budget_2014([3] * 4)
        self.assertEqual(b["limits"]["Medium"], 3)
        self.assertEqual(b["limits"]["Impossible"], 12)
        self.assertEqual((b["max_single_cr"], b["warning_total"], b["warning_single"]), (Fraction(9, 2), 3, 3))
        self.assertIsNone(budget_2014([5] * 4)["warning_total"])

    def test_2014_goblin_example_and_small_crs(self):
        r = r14([1, 1, 1], n(2, "1/4"))
        self.assertEqual((r["rating"], r["encounter_cr"], r["warning"]), ("Medium", 1, None))
        self.assertEqual(r14([1] * 4, n(8, "0", 0))["encounter_cr"], 1)
        self.assertEqual(r14([5] * 4, n(2, "1/4"))["encounter_cr"], Fraction(1, 2))

    def test_2014_single_monster_limit(self):
        self.assertEqual(r14([4] * 4, n(1, "6"))["rating"], "Medium")
        self.assertEqual(r14([4] * 4, n(1, "7"))["rating"], "Impossible")

    def test_2014_low_level_warning(self):
        self.assertIsNone(r14([3] * 4, n(3, "1"))["warning"])  # 3 is not more than 3
        self.assertIn("might be deadly", r14([3] * 4, n(4, "1"))["warning"])
        self.assertIn("might be deadly", r14([1] * 4, n(1, "1"))["warning"])  # single maximum is 0.5
        self.assertIsNone(r14([5] * 4, n(4, "5"))["warning"])

    def test_party_around_level_5_uses_the_average(self):
        self.assertEqual(r14([4, 4, 5, 5], n(4, "1/2"))["encounter_cr"], 4)
        self.assertEqual(r14([4, 5, 5, 6], n(4, "1/2"))["encounter_cr"], 2)

    def test_same_fight_in_both_versions(self):
        self.assertEqual(r14([4] * 4, n(1, "5"))["rating"], "Medium")
        self.assertIn("might be deadly", r14([4] * 4, n(1, "5"))["warning"])
        self.assertEqual(r24([4] * 4, n(1, "5"))["rating"], "High")

    def test_party_limits(self):
        for bad in ([], [0], [21], [2.5], [1] * 11):
            with self.subTest(bad), self.assertRaises(ValueError):
                check_party(bad)


if __name__ == "__main__":
    unittest.main()
