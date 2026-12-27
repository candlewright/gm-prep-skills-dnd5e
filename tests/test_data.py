"""Checks the committed monster data against rules the SRDs themselves follow."""
import re
import unittest

import support
from dice import srd_average
from srd_monsters import XP_BY_CR, load

COUNT = {"2014": 317, "2024": 330}
PAGES = {"2014": 403, "2024": 364}
FIELDS = ("name", "size", "type", "cr", "ac", "hp", "hp_formula", "page", "text")
AVERAGE = re.compile(r"(\d+) \((\d+d\d+(?: [+\u2212-] \d+)?)\)")


class DataTest(unittest.TestCase):
    def each(self):
        for rules in ("2014", "2024"):
            for m in load(rules):
                with self.subTest(rules=rules, name=m.get("name")):
                    yield rules, m

    def test_file_sizes(self):
        files = list((support.SKILL / "data").glob("monsters-*.json"))
        self.assertTrue(files)
        for f in files:
            self.assertLess(f.stat().st_size, 240 * 1024, f.name)

    def test_counts_and_order(self):
        for rules, count in COUNT.items():
            names = [m["name"] for m in load(rules)]
            self.assertEqual(len(names), count)
            self.assertEqual(len(set(n.lower() for n in names)), count)
            self.assertEqual(names, sorted(names, key=str.lower))

    def test_fields(self):
        for rules, m in self.each():
            for field in FIELDS:
                self.assertTrue(m[field], field)
            self.assertIsInstance(m["xp"], int)
            self.assertTrue(1 <= m["page"] <= PAGES[rules])

    def test_averages(self):
        for rules, m in self.each():
            self.assertEqual(m["hp"], srd_average(m["hp_formula"]))
            for printed, formula in AVERAGE.findall(m["text"]):
                self.assertEqual(int(printed), srd_average(formula), formula)

    def test_xp(self):
        for rules, m in self.each():
            if m["cr"] == "0":
                self.assertIn(m["xp"], (0, 10))
            elif (rules, m["name"]) == ("2024", "Archmage"):
                self.assertEqual(m["xp"], 8000)
            else:
                self.assertEqual(m["xp"], XP_BY_CR[m["cr"]])

    def test_lairs(self):
        self.assertFalse([m["name"] for m in load("2014") if "lair_xp" in m])
        lairs = [m for m in load("2024") if "lair_xp" in m]
        self.assertEqual(len(lairs), 27)
        for m in lairs:
            self.assertGreater(m["lair_xp"], m["xp"])

    def test_text_is_one_block(self):
        start = re.compile(r"^(Tiny|Small|Medium|Large|Huge|Gargantuan)\b.*,.*$", re.M)
        for rules, m in self.each():
            self.assertNotIn("System Reference Document", m["text"])
            self.assertNotRegex(m["text"], r"MOD SAVE|Monsters \([A-Z]\)|--|- [a-z]+ing\b|\u00ad|\ufffd")
            self.assertNotIn("--", m["name"])
            headers = start.findall(m["text"])
            self.assertEqual(len(headers), 1)
            if (rules, m["name"]) not in NO_ACTIONS:
                self.assertRegex(m["text"], r"(?m)^(Actions|Reactions)$")

    def test_spot_values(self):
        for rules in COUNT:
            ghoul = next(m for m in load(rules) if m["name"] == "Ghoul")
            self.assertEqual((ghoul["cr"], ghoul["xp"], ghoul["ac"], ghoul["hp"], ghoul["hp_formula"]),
                             ("1", 200, "12", 22, "5d8"))
        by_name = {m["name"]: m for m in load("2024")}
        self.assertEqual(by_name["Adult Red Dragon"]["xp"], 18000)
        self.assertEqual(by_name["Fire Giant"]["xp"], 5000)


# Creatures that the SRD prints without any action.
NO_ACTIONS = {("2014", "Frog"), ("2014", "Sea Horse")}

if __name__ == "__main__":
    unittest.main()
