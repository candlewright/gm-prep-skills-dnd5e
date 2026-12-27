import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import support
from encounter import run

PICKER = support.ROOT / "skills" / "stat-block-picker"


class PickerCommandLineTest(unittest.TestCase):
    def test_same_output_from_a_copied_folder_with_a_space(self):
        with tempfile.TemporaryDirectory() as temp:
            copy = Path(temp) / "with space"
            shutil.copytree(str(PICKER), str(copy), ignore=shutil.ignore_patterns("__pycache__"))

            def picker(*args):
                return subprocess.run([sys.executable, str(copy / "scripts" / "monsters.py")] + list(args), cwd=temp,
                                      env=dict(os.environ, PYTHONIOENCODING="cp1252"),
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            for args in (["show", "--rules", "2024", "Ghoul"], ["find", "--rules", "2014", "--speed", "swim"],
                         ["dice", "2d6+3"]):
                with self.subTest(args):
                    done = picker(*args)
                    self.assertEqual(done.returncode, 0)
                    out = done.stdout.decode("utf-8").replace("\r\n", "\n")
                    self.assertEqual(out.strip(), run(args)[1].strip())
            self.assertIn("\u2212", picker("show", "--rules", "2024", "Ghoul").stdout.decode("utf-8"))
            self.assertEqual(picker("rate", "--rules", "2024").returncode, 1)
            failed = picker("show", "--rules", "2014", "Ghouls")
            self.assertEqual(failed.returncode, 1)
            self.assertIn(b"Closest: Ghoul", failed.stderr)
            self.assertEqual(list(copy.rglob("__pycache__")), [])


if __name__ == "__main__":
    unittest.main()
