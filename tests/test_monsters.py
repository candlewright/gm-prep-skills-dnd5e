import unittest
from fractions import Fraction

import support  # noqa: F401
from srd_monsters import cr_value, find_by_name, load, search, senses, speeds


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

    def test_speeds(self):
        cases = {
            "Speed 0 ft., fly 40 ft. (hover)": {"walk": 0, "fly": 40},
            "Speed 30 ft., Burrow 5 ft., Climb 20 ft.": {"walk": 30, "burrow": 5, "climb": 20},
            "Speed 30 ft. (40 ft., climb 30 ft. in bear or hybrid form)": {"walk": 30, "climb": 30},
            "Speed 30 ft., 40 ft. (boar form only)": {"walk": 30},
            "Speed 10 ft., Climb or Fly 30 ft. (GM\u2019s choice)": {"walk": 10, "climb": 30, "fly": 30},
        }
        for line, expected in cases.items():
            with self.subTest(line):
                self.assertEqual(speeds({"text": "X\n" + line + "\nSpeed is a word here too"}), expected)

    def test_senses(self):
        text = "Senses blindsight 60 ft. (blind beyond this radius), Darkvision 120 ft., passive Perception 10"
        self.assertEqual(senses({"text": text}), {"blindsight": 60, "darkvision": 120})
        self.assertEqual(senses({"text": "Senses passive Perception 9"}), {})

    def test_speeds_in_the_data(self):
        for rules in ("2014", "2024"):
            monsters = load(rules)
            for m in monsters:
                with self.subTest(rules=rules, name=m["name"]):
                    self.assertIn("walk", speeds(m))
                    self.assertLessEqual(set(speeds(m)), {"walk", "burrow", "climb", "fly", "swim"})
            self.assertEqual(speeds(find_by_name(monsters, "Ghoul")), {"walk": 30})
            self.assertEqual(senses(find_by_name(monsters, "Ghoul")), {"darkvision": 60})
            self.assertEqual(speeds(find_by_name(monsters, "Aboleth"))["swim"], 40)

    def test_search_by_speed(self):
        old = load("2014")
        walkers = names(search(old, speed="walk"))
        self.assertNotIn("Shrieker", walkers)
        self.assertNotIn("Quipper", walkers)
        self.assertIn("Ghoul", walkers)
        # Checked by hand on 2026-12-27: none of the 18 undead in SRD 5.1 has a swimming speed.
        self.assertEqual(len(search(old, type="undead")), 18)
        self.assertEqual(search(old, type="undead", speed="swim"), [])
        self.assertIn("Specter", names(search(old, type="undead", speed="fly", sense="darkvision")))
        for bad in ({"speed": "teleport"}, {"sense": "smell"}):
            with self.assertRaises(ValueError):
                search(old, **bad)


if __name__ == "__main__":
    unittest.main()
