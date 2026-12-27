"""Every app refuses something else. These limits are the strictest of them."""
import io
import json
import subprocess
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def tracked(folder):
    out = subprocess.run(["git", "ls-files", "-z", "--", folder], cwd=str(ROOT),
                         stdout=subprocess.PIPE, check=True).stdout.decode("utf-8")
    return [name for name in out.split("\0") if name]


class SkillFolders(unittest.TestCase):
    def test_files(self):
        self.assertTrue(tracked("skills"))
        for name in tracked("skills"):
            with self.subTest(name):
                content = (ROOT / name).read_bytes()
                self.assertIn(Path(name).suffix, (".md", ".py", ".json"))
                self.assertLess(len(content), 256 * 1024)
                self.assertNotIn(b"\r\n", content)

    def test_zip_of_each_skill(self):
        skills = {name.split("/")[1] for name in tracked("skills")}
        for skill in sorted(skills):
            with self.subTest(skill):
                files = tracked("skills/" + skill)
                packed = io.BytesIO()
                with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED) as archive:
                    for name in files:
                        archive.write(str(ROOT / name), name.split("/", 2)[2])
                self.assertLess(len(packed.getvalue()), 500 * 1000)
                self.assertLess(sum((ROOT / name).stat().st_size for name in files), 10 * 1000 * 1000)
                self.assertLess(len(files), 100)
                self.assertIn("skills/{}/SKILL.md".format(skill), files)

    def test_no_bin_folder(self):
        self.assertEqual(tracked("bin"), [])


class Manifests(unittest.TestCase):
    def test_names(self):
        folder = ROOT / ".claude-plugin"
        market = json.loads((folder / "marketplace.json").read_text(encoding="utf-8"))
        plugin = json.loads((folder / "plugin.json").read_text(encoding="utf-8"))
        # The sibling repository's marketplace is "candlewright". The same name would replace it.
        self.assertEqual(market["name"], "candlewright-dnd5e")
        self.assertEqual([(p["name"], p["source"]) for p in market["plugins"]], [("gm-prep-skills-dnd5e", "./")])
        self.assertEqual(plugin["name"], "gm-prep-skills-dnd5e")


if __name__ == "__main__":
    unittest.main()
