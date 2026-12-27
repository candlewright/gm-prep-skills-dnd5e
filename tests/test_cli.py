import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import support
from encounter import run

R14 = ("--rules", "2014")
R24 = ("--rules", "2024")
P3 = ("--party", "3,3,3,3")


class CommandLineTest(unittest.TestCase):
    def ok(self, *args):
        code, out, err = run(list(args))
        self.assertEqual((code, err), (0, ""))
        return out

    def fails(self, *args):
        code, out, err = run(list(args))
        self.assertEqual((code, out), (1, ""))
        self.assertEqual(len(err.strip().split("\n")), 1)
        self.assertTrue(err.strip())
        return err

    def test_rate_2014(self):
        out = self.ok("rate", *R14, *P3, "--monsters", "4 Ghoul")
        for text in ["A5E SRD method; SRD 5.1 has no encounter-building rules", "Rating: Medium",
                     "might be deadly", "Encounter CR: 4", "Total XP: 800", "Total hit points: 88"]:
            self.assertIn(text, out)

    def test_rate_2024(self):
        out = self.ok("rate", *R24, *P3, "--monsters", "4 Ghoul")
        for text in ["Rating: Moderate", "Total XP: 800", "100 XP unspent"]:
            self.assertIn(text, out)
        self.assertNotRegex(out, "A5E|deadly")

    def test_budget(self):
        self.assertRegex(self.ok("budget", *R24, *P3), r"(?s)Low.*600.*Moderate.*900.*High.*1,600")
        self.assertRegex(self.ok("budget", *R14, *P3), r"(?i)might be deadly.*above 3\b")

    def test_names_with_commas(self):
        out = self.ok("rate", *R14, *P3, "--monsters", "1 Elf, Drow, 2 Ghoul")
        self.assertIn("1 x Elf, Drow", out)
        self.assertIn("2 x Ghoul", out)

    def test_creature_from_the_notes(self):
        out = self.ok("rate", *R24, *P3, "--monsters", "3 Drowned [CR 1/2]")
        self.assertIn("Total XP: 300", out)
        self.assertRegex(out, "(?i)hit points.*not include.*Drowned")

    def test_lair(self):
        party = ["--party", "15,15,15,15,15,15"]
        out = self.ok("rate", *R24, *party, "--monsters", "1 Adult Red Dragon")
        self.assertRegex(out, r"(?s)Total XP: 18,000.*20,000 XP in its lair")
        self.assertIn("Total XP: 20,000", self.ok("rate", *R24, *party, "--monsters", "1 Adult Red Dragon [lair]"))
        self.fails("rate", *R24, *party, "--monsters", "1 Ghoul [lair]")
        self.fails("rate", *R14, *party, "--monsters", "1 Adult Red Dragon [lair]")

    def test_show_find_dice(self):
        self.assertRegex(self.ok("show", *R14, "ghoul"), r"(?s)SRD 5\.1, page \d+.*Claws")
        self.assertIn("Ghoul", self.ok("find", *R24, "--cr", "1/4-3", "--type", "undead"))
        self.assertIn("No monsters match", self.ok("find", *R24, "--cr", "30", "--type", "ooze"))
        self.assertIn("minimum 5, average 10, maximum 15", self.ok("dice", "2d6+3"))
        self.assertRegex(self.ok("dice", "5d8"), r"average 22\.5,.*(?s:.*)in a stat block: 22\b")
        self.assertRegex(self.ok("dice", "1d4-3"), r"average -0\.5,.*(?s:.*)in a stat block: 1\b")

    def test_cr_range(self):
        self.assertIn("Ghoul", self.ok("find", *R14, "--cr", "1", "--type", "undead"))
        for bad in ["5-", "-5", "3-1", "-"]:
            with self.subTest(bad):
                self.assertIn("range", self.fails("find", *R14, "--cr=" + bad))

    def test_find_by_speed_and_sense(self):
        out = self.ok("find", *R14, "--speed", "swim", "--type", "beast")
        self.assertIn("Crocodile", out)
        self.assertNotRegex(out, "Aboleth|Ape")
        self.assertRegex(out, r"(?m)^Crocodile: Large beast, CR 1/2, 100 XP, page \d+, swim 30 ft\.$")
        both = self.ok("find", *R14, "--speed", "Fly", "--sense", "darkvision", "--type", "undead", "--cr", "1")
        self.assertRegex(both, r"(?m)^Specter: .*, fly 50 ft\., darkvision 60 ft\.$")
        self.assertIn("Specter", self.ok("find", *R24, "--speed", "fly", "--sense", "darkvision", "--cr", "1"))
        self.assertIn("swim", self.fails("find", *R14, "--speed", "teleport"))

    def test_eighths_are_not_cut(self):
        self.assertIn("Encounter CR: 0.125", self.ok("rate", *R14, "--party", "5,5,5,5", "--monsters", "1 Bandit"))
        self.assertIn("add up to 3.125,", self.ok("rate", *R14, *P3, "--monsters", "1 Bandit, 3 Ghoul"))

    def test_bad_input(self):
        self.assertIn("--rules", self.fails("rate", *P3, "--monsters", "1 Ghoul"))
        self.assertIn("Ghoul", self.fails("rate", *R14, *P3, "--monsters", "2 Ghouls"))
        for m in ["Ghoul", "0 Ghoul", "", "1 Drowned [CR 1/3]"]:
            self.fails("rate", *R14, *P3, "--monsters", m)
        self.fails("rate", "--rules", "5e", *P3, "--monsters", "1 Ghoul")
        self.fails("budget", *R24, "--party", "3,x")
        self.fails("nonsense")

    def test_runs_from_a_copied_folder_with_a_space(self):
        with tempfile.TemporaryDirectory() as temp:
            copy = Path(temp) / "with space"
            shutil.copytree(str(support.SKILL), str(copy), ignore=shutil.ignore_patterns("__pycache__"))
            done = subprocess.run(
                [sys.executable, str(copy / "scripts" / "encounter.py"), "show", *R24, "Ghoul"],
                cwd=temp, env=dict(os.environ, PYTHONIOENCODING="cp1252"), stdout=subprocess.PIPE)
            self.assertEqual(done.returncode, 0)
            self.assertIn("\u2212", done.stdout.decode("utf-8"))
            self.assertEqual(list(copy.rglob("__pycache__")), [])

    def test_help(self):
        self.assertIn("rate", self.ok())
        self.assertIn("rate", self.ok("--help"))
        self.assertIn("--party", self.ok("rate", "--help"))

    def test_total_above_the_high_budget(self):
        self.assertIn("above the High budget", self.ok("rate", *R24, "--party", "1", "--monsters", "1 Ghoul"))


if __name__ == "__main__":
    unittest.main()
