import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import support

sys.path.insert(0, str(support.ROOT / "skills" / "trap-and-hazard-maker" / "scripts"))
from dice import srd_average  # noqa: E402
from trap import run  # noqa: E402

SKILL = support.ROOT / "skills" / "trap-and-hazard-maker"
DATA = {rules: json.loads((SKILL / "data" / "traps-{}.json".format(rules)).read_text(encoding="utf-8"))
        for rules in ("2014", "2024")}


class TrapTest(unittest.TestCase):
    def ok(self, *args):
        code, out, err = run(list(args))
        self.assertEqual((code, err), (0, ""))
        return out

    def fails(self, *args):
        code, out, err = run(list(args))
        self.assertEqual((code, out), (1, ""))
        self.assertEqual(len(err.strip().split("\n")), 1)
        return err

    def test_2014_tables(self):
        # Typed from SRD 5.1, page 196.
        damage = {
            "setback": ("1d10", "2d10", "4d10", "10d10"),
            "dangerous": ("2d10", "4d10", "10d10", "18d10"),
            "deadly": ("4d10", "10d10", "18d10", "24d10"),
        }
        other = {"setback": ("10\u201311", "+3 to +5"), "dangerous": ("12\u201315", "+6 to +8"),
                 "deadly": ("16\u201320", "+9 to +12")}
        levels = ((1, 4), (5, 10), (11, 16), (17, 20))
        for danger, row in damage.items():
            for ends, dice in zip(levels, row):
                for level in ends:
                    with self.subTest(danger=danger, level=level):
                        out = self.ok("numbers", "--rules", "2014", "--level", str(level), "--danger", danger)
                        self.assertIn("Damage: {} ({})".format(srd_average(dice), dice), out)
                        self.assertIn("Save DC: " + other[danger][0], out)
                        self.assertIn("Attack bonus: " + other[danger][1], out)
                        self.assertIn("SRD 5.1, page 196", out)

    def test_names_and_pages(self):
        pages = lambda rules, kind: {t["name"]: t["page"] for t in DATA[rules][kind]}  # noqa: E731
        self.assertEqual(pages("2014", "traps"), {
            "Collapsing Roof": 196, "Falling Net": 196, "Fire-Breathing Statue": 197, "Pits": 197,
            "Poison Darts": 197, "Poison Needle": 198, "Rolling Sphere": 198, "Sphere of Annihilation": 198})
        self.assertEqual(pages("2024", "traps"), {
            "Collapsing Roof": 199, "Falling Net": 199, "Fire-Casting Statue": 199, "Hidden Pit": 200,
            "Poisoned Darts": 200, "Poisoned Needle": 200, "Rolling Stone": 201, "Spiked Pit": 201})
        self.assertEqual(pages("2014", "hazards"), {"Falling": 86, "Suffocating": 86})
        self.assertEqual(pages("2024", "hazards"), {
            "Burning": 178, "Dehydration": 181, "Falling": 182, "Malnutrition": 185, "Suffocation": 189,
            "Deep Water": 195, "Extreme Cold": 195, "Extreme Heat": 195, "Frigid Water": 195,
            "Heavy Precipitation": 195, "High Altitude": 195, "Slippery Ice": 195, "Strong Wind": 195,
            "Thin Ice": 195})

    def test_scaled_values(self):
        # Typed from SRD 5.2.1, pages 199 to 201: level, trap, what the text has to say.
        cases = [
            (4, "Collapsing Roof", ["DC 13 Dexterity", "11 (2d10) Bludgeoning"]),
            (5, "Collapsing Roof", ["DC 15 Dexterity", "22 (4d10) Bludgeoning"]),
            (16, "Collapsing Roof", ["DC 17 Dexterity", "55 (10d10)"]),
            (17, "Collapsing Roof", ["DC 19 Dexterity", "99 (18d10)", "DC 11 Wisdom"]),
            (3, "Falling Net", ["DC 10 Dexterity", "DC 10 Strength"]),
            (10, "Falling Net", ["DC 12 Dexterity", "DC 12 Strength", "DC 11 Wisdom", "DC 13 Dexterity (Sleight"]),
            (11, "Falling Net", ["DC 14 Dexterity"]), (20, "Falling Net", ["DC 16 Dexterity"]),
            (5, "Fire-Casting Statue", ["30-foot Cone", "22 (4d10) Fire", "DC 15 Dexterity", "DC 10 Wisdom"]),
            (11, "Fire-Casting Statue", ["60-foot Cone", "55 (10d10)"]),
            (20, "Fire-Casting Statue", ["120-foot Cone", "99 (18d10)"]),
            (1, "Hidden Pit", ["10-foot-deep", "3 (1d6)"]), (7, "Hidden Pit", ["30-foot-deep", "10 (3d6)"]),
            (12, "Hidden Pit", ["60-foot-deep", "21 (6d6)"]), (18, "Hidden Pit", ["120-foot-deep", "42 (12d6)"]),
            (6, "Poisoned Darts", ["7 (2d6)", "1d3 darts"]), (13, "Poisoned Darts", ["14 (4d6)"]),
            (19, "Poisoned Darts", ["24 (7d6)"]),
            (2, "Poisoned Needle", ["DC 11 Constitution", "5 (1d10)"]),
            (8, "Poisoned Needle", ["DC 13 Constitution", "11 (2d10)"]),
            (14, "Poisoned Needle", ["DC 15 Constitution", "22 (4d10)"]),
            (17, "Poisoned Needle", ["DC 17 Constitution", "55 (10d10)"]),
            (4, "Spiked Pit", ["10-foot-deep", "3 (1d6)", "9 (2d8)"]),
            (9, "Spiked Pit", ["30-foot-deep", "10 (3d6)", "13 (3d8)"]),
            (15, "Spiked Pit", ["60-foot-deep", "21 (6d6)", "36 (8d8)"]),
            (20, "Spiked Pit", ["120-foot-deep", "42 (12d6)", "58 (13d8)"]),
            (11, "Rolling Stone", ["DC 15 Dexterity", "55 (10d10)", "AC 17, HP 100"]),
        ]
        for level, name, parts in cases:
            with self.subTest(name=name, level=level):
                out = self.ok("show", "--rules", "2024", "--level", str(level), name)
                for part in parts:
                    self.assertIn(part, out)
                self.assertNotIn("At Higher Levels", out)

    def test_averages(self):
        for rules in DATA:
            for level in ("1", "5", "11", "17"):
                for item in DATA[rules]["traps"]:
                    out = self.ok("show", "--rules", rules, "--level", level, item["name"])
                    for average, dice in re.findall(r"(\d+) \((\d+d\d+)\)", out):
                        with self.subTest(rules=rules, name=item["name"], dice=dice):
                            self.assertEqual(int(average), srd_average(dice))

    def test_examples(self):
        low = self.ok("examples", "--rules", "2024", "--level", "3")
        self.assertIn("Collapsing Roof: deadly at levels 1\u20134, page 199", low)
        self.assertIn("Hidden Pit: nuisance at levels 1\u20134, page 200", low)
        self.assertNotIn("Rolling Stone", low)
        self.assertIn("deadly at levels 5\u201310", self.ok("examples", "--rules", "2024", "--level", "10"))
        self.assertIn("Rolling Stone: deadly at levels 11\u201316", self.ok("examples", "--rules", "2024", "--level", "16"))
        self.assertIn("Rolling Stone: nuisance at levels 17\u201320", self.ok("examples", "--rules", "2024", "--level", "17"))
        old = self.ok("examples", "--rules", "2014")
        self.assertIn("Fire-Breathing Statue: magic trap, page 197", old)
        self.assertIn("Pits: mechanical trap (Simple Pit, Hidden Pit, Locking Pit, Spiked Pit), page 197", old)

    def test_show(self):
        self.assertIn("Warning", self.ok("show", "--rules", "2024", "--level", "3", "Rolling Stone"))
        self.assertNotIn("Warning", self.ok("show", "--rules", "2024", "--level", "3", "Spiked Pit"))
        self.assertIn("DC 20 Strength", self.ok("show", "--rules", "2014", "Locking Pit"))
        self.assertIn("DC 10 Constitution", self.ok("show", "--rules", "2024", "extreme cold"))
        needle = self.ok("show", "--rules", "2024", "--level", "3", "Poisoned Needle")
        self.assertIn("Poisoned condition for 1 hour", needle)
        water = self.ok("show", "--rules", "2024", "Dehydration")
        self.assertRegex(water, r"Medium: 1 gallon\nLarge: 4 gallons")
        self.assertRegex(self.ok("show", "--rules", "2024", "Malnutrition"), r"Tiny: 1/4 pound\nSmall: 1 pound")
        self.assertIn("Extreme Cold", self.ok("hazards", "--rules", "2024"))
        self.assertNotIn("Extreme Cold", self.ok("hazards", "--rules", "2014"))

    def test_errors(self):
        self.assertIn("examples", self.fails("numbers", "--rules", "2024", "--level", "3", "--danger", "deadly"))
        for level in ("0", "21", "x"):
            self.fails("numbers", "--rules", "2014", "--level", level, "--danger", "deadly")
            self.fails("examples", "--rules", "2024", "--level", level)
        self.fails("numbers", "--rules", "2014", "--level", "3", "--danger", "nuisance")
        self.fails("numbers", "--level", "3", "--danger", "deadly")
        self.assertIn("--level", self.fails("examples", "--rules", "2024"))
        self.assertIn("--level", self.fails("show", "--rules", "2024", "Spiked Pit"))
        self.assertIn("Closest: Hidden Pit", self.fails("show", "--rules", "2024", "--level", "3", "Hiden Pit"))

    def test_copied_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            copy = Path(temp) / "with space"
            shutil.copytree(str(SKILL), str(copy), ignore=shutil.ignore_patterns("__pycache__"))
            done = subprocess.run([sys.executable, str(copy / "scripts" / "trap.py"), "show", "--rules", "2024",
                                   "--level", "3", "Hidden Pit"], cwd=temp,
                                  env=dict(os.environ, PYTHONIOENCODING="cp1252"),
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual((done.returncode, done.stderr), (0, b""))
            self.assertIn("pit\u2019s lid", done.stdout.decode("utf-8"))
            self.assertEqual(list(copy.rglob("__pycache__")), [])


if __name__ == "__main__":
    unittest.main()
