"""The skills that share scripts and data must hold identical copies."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import support

TOOL = support.ROOT / "tools" / "sync_shared.py"


def copy(root, *options):
    return subprocess.run([sys.executable, str(TOOL), "--root", str(root)] + list(options),
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def check(root):
    return copy(root, "--check")


class SyncTest(unittest.TestCase):
    def test_copies_are_identical(self):
        done = check(support.ROOT)
        self.assertEqual(done.returncode, 0, done.stdout.decode("utf-8", "replace"))

    def test_finds_a_changed_a_missing_and_an_extra_file(self):
        with tempfile.TemporaryDirectory() as temp:
            shutil.copytree(str(support.ROOT / "skills"), str(Path(temp) / "skills"),
                            ignore=shutil.ignore_patterns("__pycache__"))
            self.assertEqual(check(temp).returncode, 0)
            picker = Path(temp) / "skills" / "stat-block-picker"
            with open(str(picker / "scripts" / "dice.py"), "ab") as f:
                f.write(b"#")
            (picker / "scripts" / "lookup.py").unlink()
            (picker / "data" / "monsters-2014-9.json").write_text("[]")
            done = check(temp)
            self.assertEqual(done.returncode, 1)
            for name in (b"dice.py", b"lookup.py", b"monsters-2014-9.json"):
                self.assertIn(name, done.stdout)
            self.assertEqual(copy(temp).returncode, 0)
            done = check(temp)
            self.assertEqual(done.returncode, 0, done.stdout.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
