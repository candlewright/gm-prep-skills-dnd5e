"""The table of abilities has to agree with the class lists of both SRDs, and the script with the table."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import support

SKILL = support.ROOT / "skills" / "scene-stress-test"
sys.path.insert(0, str(SKILL / "scripts"))
from abilities import run  # noqa: E402

TABLE = json.loads((SKILL / "data" / "abilities.json").read_text(encoding="utf-8"))
SCENES = {"mystery", "journey", "infiltration", "chase", "social", "siege", "horror"}
# The text of SRD 5.1 gives no level for these. The class tables have them at 1st level.
FIRST_LEVEL = {("2014", "Divine Sense"), ("2014", "Natural Explorer")}


class Table(unittest.TestCase):
    def test_entries(self):
        self.assertLessEqual(len(TABLE), 60)
        names = [entry["name"] for entry in TABLE]
        self.assertEqual(names, sorted(set(names)))
        for entry in TABLE:
            with self.subTest(entry["name"]):
                self.assertTrue(entry["scenes"])
                self.assertLessEqual(set(entry["scenes"]), SCENES)
                self.assertTrue("2014" in entry or "2024" in entry)
                for rules in ("2014", "2024"):
                    self.assertTrue(rules not in entry or entry[rules].get("does", entry.get("does")))

    def test_agrees_with_the_srd(self):
        for rules in ("2014", "2024"):
            data = json.loads((support.ROOT / "tests" / "data" / "abilities-{}.json".format(rules)).read_text(
                encoding="utf-8"))
            for entry in TABLE:
                with self.subTest(entry["name"], rules=rules):
                    name = entry["name"]
                    if rules not in entry:
                        self.assertNotIn(name, data["spells"])
                        self.assertFalse(any(name in features for features in data["features"].values()))
                        continue
                    here = entry[rules]
                    if entry["kind"] == "spell":
                        self.assertEqual((here["classes"], here["page"]),
                                         (data["spells"][name]["classes"], data["spells"][name]["page"]))
                        continue
                    (owner, level), = here["classes"].items()
                    feature = data["features"][owner][here.get("under", name)]
                    expected = 1 if (rules, name) in FIRST_LEVEL else feature["level"]
                    self.assertEqual((level, here["page"]), (expected, feature["page"]))


class Script(unittest.TestCase):
    def ok(self, rules, party):
        code, out, err = run(["--rules", rules, "--party", party])
        self.assertEqual((code, err), (0, ""))
        return out

    def fails(self, *args):
        code, out, err = run(list(args))
        self.assertEqual((code, out), (1, ""))
        self.assertEqual(len(err.strip().split("\n")), 1)
        return err

    def names(self, rules, party):
        """The abilities listed for a class, without those through a feat."""
        out = self.ok(rules, party).split("Through a feat")[0]
        return {entry["name"] for entry in TABLE if "\n{} (".format(entry["name"]) in out}

    def test_levels(self):
        for rules in ("2014", "2024"):
            with self.subTest(rules):
                self.assertIn("Zone of Truth", self.names(rules, "Cleric 3"))
                self.assertNotIn("Speak with Dead", self.names(rules, "Cleric 3"))
                self.assertLessEqual({"Zone of Truth", "Speak with Dead"}, self.names(rules, "Cleric 5"))
                self.assertNotIn("Aura of Courage", self.names(rules, "Paladin 9"))
                self.assertIn("Aura of Courage", self.names(rules, "Paladin 10"))
                self.assertNotIn("Turn Undead", self.names(rules, "Cleric 1"))
                self.assertIn("Turn Undead", self.names(rules, "Cleric 2"))

    def test_versions(self):
        self.assertNotIn("Speak with Dead", self.names("2014", "Wizard 20"))
        self.assertIn("Speak with Dead", self.names("2024", "Wizard 5"))
        self.assertIn("Natural Explorer", self.names("2014", "Ranger 1"))
        self.assertNotIn("Natural Explorer", self.names("2024", "Ranger 20"))

    def test_level_three_party(self):
        party = "Rogue 3, Fighter 3, Wizard 3, Cleric 3"
        for rules in ("2014", "2024"):
            with self.subTest(rules):
                names = self.names(rules, party)
                self.assertLessEqual({"Zone of Truth", "Detect Thoughts", "Knock", "Invisibility"}, names)
                self.assertFalse(names & {"Speak with Dead", "Fly", "Tiny Hut", "Dimension Door", "Clairvoyance",
                                          "Pass without Trace"})

    def test_who_and_source(self):
        out = self.ok("2024", "Bard 5, wizard 5, Cleric 1")
        page = next(e for e in TABLE if e["name"] == "Speak with Dead")["2024"]["page"]
        self.assertIn("\nSpeak with Dead (Bard 5, Wizard 5: could have) | mystery | SRD 5.2.1, page {}\n".format(page), out)
        self.assertIn("\nTurn Undead (Cleric 2: known)", self.ok("2014", "Cleric 2"))

    def test_multiclass(self):
        names = self.names("2024", "Rogue 2/Wizard 3")
        self.assertIn("Cunning Action", names)
        self.assertIn("Detect Thoughts", names)
        self.assertNotIn("Speak with Dead", names)

    def test_feat(self):
        out = self.ok("2024", "Fighter 1")
        self.assertIn("Find Familiar", out.split("Through a feat")[1])
        self.assertNotIn("Knock", out)
        self.assertNotIn("Through a feat", self.ok("2014", "Fighter 1"))
        # What the party has through a class is not listed twice.
        self.assertNotIn("\nFind Familiar (", self.ok("2024", "Wizard 1").split("Through a feat")[1])

    def test_nothing(self):
        self.assertIn("Nothing on the list", self.ok("2014", "Fighter 1"))

    def test_errors(self):
        self.assertIn("Cleric", self.fails("--rules", "2024", "--party", "Clerik 3"))
        for party in ("Cleric 0", "Cleric 21", "Cleric", "", "Cleric 11/Wizard 10", "3", "Cleric 3,"):
            with self.subTest(party):
                self.fails("--rules", "2024", "--party", party)
        self.fails("--party", "Cleric 3")
        self.fails("--rules", "2023", "--party", "Cleric 3")

    def test_copied_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "a skill"
            shutil.copytree(str(SKILL), str(copy), ignore=shutil.ignore_patterns("__pycache__"))
            env = dict(os.environ, PYTHONIOENCODING="cp1252")
            env.pop("PYTHONUTF8", None)
            done = subprocess.run([sys.executable, str(copy / "scripts" / "abilities.py"), "--rules", "2024",
                                   "--party", "Cleric 3"], cwd=folder, env=env, stdout=subprocess.PIPE)
            self.assertEqual(done.returncode, 0)
            self.assertIn("Zone of Truth", done.stdout.decode("utf-8"))
            self.assertEqual(list(copy.rglob("__pycache__")), [])


if __name__ == "__main__":
    unittest.main()
