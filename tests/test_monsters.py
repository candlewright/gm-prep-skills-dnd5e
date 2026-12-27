import unittest
from fractions import Fraction

import support  # noqa: F401
from srd_monsters import cr_value, find_by_name, search


def monster(name, cr, type="Undead", size="Medium", text=""):
    return {"name": name, "cr": cr, "type": type, "size": size, "text": text}


SAMPLE = [
    monster("Ghoul", "1", text="Speed 30 ft."),
    monster("Rat", "0", "Beast", "Tiny"),
    monster("Ogre Zombie", "2", size="Large"),
    monster("Skeleton", "1/4", text="Speed 30 ft., swim 10 ft."),
    monster("Wight", "3"),
    monster("Lich", "21"),
]


def names(found):
    return [m["name"] for m in found]


class MonsterLookupTest(unittest.TestCase):
    def test_cr_value(self):
        self.assertEqual(cr_value("1/8"), Fraction(1, 8))
        self.assertEqual(cr_value("30"), 30)
        for bad in ["", "1/3", "31", "-1", "x", "0.5", "2/2"]:
            with self.subTest(bad), self.assertRaises(ValueError):
                cr_value(bad)

    def test_name_ignores_case(self):
        self.assertEqual(find_by_name(SAMPLE, "gHOUL")["name"], "Ghoul")

    def test_unknown_name_suggests(self):
        with self.assertRaisesRegex(ValueError, "Ghoul"):
            find_by_name(SAMPLE, "Ghouls")

    def test_search(self):
        found = search(SAMPLE, cr_min="1/4", cr_max="3", type="undead")
        self.assertEqual(names(found), ["Skeleton", "Ghoul", "Ogre Zombie", "Wight"])
        self.assertEqual(names(search(SAMPLE, size="large")), ["Ogre Zombie"])
        self.assertEqual(names(search(SAMPLE, text="SWIM")), ["Skeleton"])
        self.assertEqual(search(SAMPLE, cr_min="30"), [])


if __name__ == "__main__":
    unittest.main()
