"""The list of escape tools has to agree with the class lists of both SRDs."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "skills" / "escape-scene" / "references" / "escape-tools.md"


def cell(text):
    """Read "Rogue 2, Thief 3 (p. 40)" into ({class: level}, page)."""
    match = re.match(r"(.+) \(p\. (\d+)\)$", text)
    return {part.rsplit(" ", 1)[0]: int(part.rsplit(" ", 1)[1]) for part in match[1].split(", ")}, int(match[2])


class EscapeTools(unittest.TestCase):
    def test_every_entry(self):
        rows = [[c.strip() for c in line.strip("|").split("|")]
                for line in LIST.read_text(encoding="utf-8").split("\n") if re.match(r"\| [A-Z]", line)]
        self.assertEqual(rows.pop(0), ["Tool", "2014", "2024", "In an escape"])
        self.assertLessEqual(len(rows), 25)
        self.assertGreater(len(rows), 20)
        self.assertEqual(len({row[0] for row in rows}), len(rows))
        for column, rules in enumerate(("2014", "2024"), 1):
            data = json.loads((ROOT / "tests" / "data" / "abilities-{}.json".format(rules)).read_text(encoding="utf-8"))
            for row in rows:
                with self.subTest(tool=row[0], rules=rules):
                    classes, page = cell(row[column])
                    if row[0] in data["spells"]:
                        self.assertEqual((classes, page), (data["spells"][row[0]]["classes"], data["spells"][row[0]]["page"]))
                    else:
                        (name, level), = classes.items()
                        self.assertEqual({"level": level, "page": page}, data["features"][name][row[0]])


if __name__ == "__main__":
    unittest.main()
