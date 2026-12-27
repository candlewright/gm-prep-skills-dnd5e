"""Copies the scripts and data that several skills share. Each skill folder has to work alone.

python tools/sync_shared.py          copy from encounter-builder
python tools/sync_shared.py --check  list differences, and exit with 1 if there are any
"""
import argparse
import shutil
import sys
from pathlib import Path

SOURCE = "encounter-builder"
CLI = ["scripts/cli.py", "scripts/dice.py"]
MONSTERS = CLI + ["scripts/lookup.py", "scripts/srd_monsters.py"]
# Skill: the scripts it takes, and the pattern of the data files that it takes, if any.
COPIES = {
    "stat-block-picker": (MONSTERS, "data/monsters-*.json"),
    "trap-and-hazard-maker": (CLI, None),
    "scene-stress-test": (CLI, None),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    skills, problems = args.root / "skills", []
    for skill, (modules, data) in COPIES.items():
        source, target = skills / SOURCE, skills / skill
        wanted = modules + (
            [f.relative_to(source).as_posix() for f in sorted(source.glob(data))] if data else [])
        extra = {f.relative_to(target).as_posix() for f in target.glob(data)} - set(wanted) if data else set()
        for name in wanted:
            if (target / name).is_file() and (target / name).read_bytes() == (source / name).read_bytes():
                continue
            problems.append("{}/{} differs or is missing".format(skill, name))
            if not args.check:
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(str(source / name), str(target / name))
        for name in sorted(extra):
            problems.append("{}/{} should not be there".format(skill, name))
            if not args.check:
                (target / name).unlink()
    if args.check:
        print("\n".join(problems) or "All copies are identical.")
        sys.exit(1 if problems else 0)
    print("Copied." if problems else "Nothing to copy.")


if __name__ == "__main__":
    main()
