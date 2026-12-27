#!/usr/bin/env python3
"""Lists the D&D 5e SRD spells and features that a party could have and that can end a prepared scene.

Uses no network and writes no files.
"""
import difflib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import cli  # noqa: E402

SOURCE = {"2014": "SRD 5.1", "2024": "SRD 5.2.1"}
CLASSES = ("Barbarian", "Bard", "Cleric", "Druid", "Fighter", "Monk", "Paladin", "Ranger", "Rogue", "Sorcerer",
           "Warlock", "Wizard")
FEAT_LISTS = ("Cleric", "Druid", "Wizard")
MISSING = ("Not on this list: spells that come from a subclass, a species, a magic item or a book other than the SRD. "
           "Look for those in the notes.")


def load():
    path = Path(__file__).resolve().parent.parent / "data" / "abilities.json"
    return json.loads(path.read_text(encoding="utf-8"))


def read_class(text):
    """Read "Wizard 3" into ("Wizard", 3)."""
    match = re.fullmatch(r"([A-Za-z]+)\s+(\d+)", text.strip())
    if not match:
        raise ValueError('"{}" is not a class and a level. Write the party as "Rogue 3, Cleric 3", and a character '
                         'with two classes as "Rogue 2/Wizard 1".'.format(text.strip()))
    name, level = match[1].capitalize(), int(match[2])
    if name not in CLASSES:
        close = difflib.get_close_matches(name, CLASSES, 1)
        raise ValueError('"{}" is not a class in the SRD.{}'.format(
            match[1], " Closest: {}.".format(close[0]) if close else " The classes: {}.".format(", ".join(CLASSES))))
    return name, level


def read_party(text):
    """Read "Rogue 2/Wizard 3, Cleric 5" into [("Rogue", 2), ("Wizard", 3), ("Cleric", 5)]."""
    party = []
    for character in text.split(","):
        classes = [read_class(part) for part in character.split("/")]
        if any(level < 1 for _, level in classes) or sum(level for _, level in classes) > 20:
            raise ValueError('"{}" is not a level from 1 to 20.'.format(character.strip()))
        party += classes
    return party


def describe(entry, rules, who):
    here = entry[rules]
    return "{} ({}) | {} | {}, page {}\n  {}".format(
        entry["name"], who, ", ".join(entry["scenes"]), SOURCE[rules], here["page"], here.get("does", entry.get("does")))


def list_command(args):
    party = read_party(args.party)
    listed, by_feat = [], []
    for entry in load():
        if args.rules not in entry:
            continue
        classes = entry[args.rules]["classes"]
        who = list(dict.fromkeys(
            "{} {}".format(name, level) for name, level in party if level >= classes.get(name, 21)))
        if who:
            certainty = "known" if entry["kind"] == "feature" else "could have"
            listed.append(describe(entry, args.rules, "{}: {}".format(", ".join(who), certainty)))
        # For these classes, level 1 means a cantrip or a spell of level 1.
        elif args.rules == "2024" and entry["kind"] == "spell" and any(classes.get(c) == 1 for c in FEAT_LISTS):
            by_feat.append(describe(entry, args.rules, "any character: could have"))
    lines = ["Rules: {}. Party: {}".format(args.rules, args.party.strip()),
             '"known": every character of that class and level has it. "could have": the class can have it.', ""]
    lines += listed or ["Nothing on the list for these classes and levels."]
    if by_feat:
        lines += ["", "Through a feat (Magic Initiate, which the Acolyte and Sage backgrounds give). Only if the "
                      "notes give a character that feat or background:", ""] + by_feat
    return "\n".join(lines + ["", MISSING])


def build_parser():
    parser = cli.Parser(prog="abilities.py", description=__doc__)
    parser.add_argument("--rules", required=True, choices=("2014", "2024"), help="rules version")
    parser.add_argument("--party", required=True, help='such as "Rogue 3, Fighter 3, Rogue 2/Wizard 1"')
    parser.set_defaults(command=list_command)
    return parser


def run(args):
    return cli.run(build_parser(), args)


if __name__ == "__main__":
    cli.main(build_parser())
