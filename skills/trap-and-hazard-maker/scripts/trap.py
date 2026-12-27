#!/usr/bin/env python3
"""Gives the numbers of D&D 5e SRD traps and hazards. Uses no network and writes no files."""
import difflib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import cli  # noqa: E402
from dice import srd_average  # noqa: E402

SOURCE = {"2014": "SRD 5.1", "2024": "SRD 5.2.1"}
RANGES = ((1, 4), (5, 10), (11, 16), (17, 20))
LOW_LEVEL = ("Warning: this trap is for levels {} and higher. For characters of a lower level it can be deadlier "
             "than its severity says.")


def load(rules):
    path = Path(__file__).resolve().parent.parent / "data" / "traps-{}.json".format(rules)
    return json.loads(path.read_text(encoding="utf-8"))


def level_range(level):
    """Return the position of the range that a level falls in."""
    if level is None:
        raise ValueError("Give the characters' level with --level.")
    if not level.isdigit() or not 1 <= int(level) <= 20:
        raise ValueError('"{}" is not a level from 1 to 20.'.format(level))
    return next(i for i, (low, high) in enumerate(RANGES) if low <= int(level) <= high)


def label(low, high):
    return "levels {}\u2013{}".format(low, high)


def severity_at(trap, position):
    """The severity for that range of levels, or None below the levels of the trap."""
    low = RANGES[position][0]
    if trap["scales"]:
        return trap["severity"][0][0]
    return next((word for word, first, last in trap["severity"] if first <= low <= last), None)


def numbers_command(args):
    if args.rules == "2024":
        raise ValueError("SRD 5.2.1 has no table of trap damage. Use examples and show, and build on an example trap.")
    position = level_range(args.level)
    table = load("2014")["table"]
    row, levels = table["danger"][args.danger], label(*RANGES[position])
    dice = row["damage"]["{}\u2013{}".format(*RANGES[position])]
    return "\n".join([
        "Rules: 2014", "Danger: {}, {}".format(args.danger, levels), "Save DC: " + row["dc"],
        "Attack bonus: " + row["attack"], "Damage: {} ({})".format(srd_average(dice), dice),
        "A trap has a save or an attack roll. The table names no damage type, area or duration.",
        "Source: {}, page {}".format(SOURCE["2014"], table["page"])])


def examples_command(args):
    traps = load(args.rules)["traps"]
    if args.rules == "2014":
        lines = ["Sample traps in {}. They have no levels:".format(SOURCE["2014"])]
        for trap in traps:
            parts = " ({})".format(", ".join(trap["parts"])) if "parts" in trap else ""
            lines.append("{}: {}{}, page {}".format(trap["name"], trap["kind"], parts, trap["page"]))
        return "\n".join(lines)
    position = level_range(args.level)
    lines = ["Example traps in {} for level {}:".format(SOURCE["2024"], args.level)]
    for trap in traps:
        word = severity_at(trap, position)
        if word:
            lines.append("{}: {} at {}, page {}. Trigger: {}".format(
                trap["name"], word, label(*RANGES[position]), trap["page"], trap["trigger"]))
    return "\n".join(lines)


def hazards_command(args):
    lines = ["Hazards in {}:".format(SOURCE[args.rules])]
    return "\n".join(lines + ["{name}, page {page}".format(**h) for h in load(args.rules)["hazards"]])


def show_command(args):
    data, wanted = load(args.rules), " ".join(args.name).lower()
    names = {}
    for item in data["traps"] + data["hazards"]:
        for name in [item["name"]] + item.get("parts", []):
            names[name.lower()] = item
    if wanted not in names:
        close = difflib.get_close_matches(wanted, names, 3)
        found = ", ".join(sorted({n.title().replace(" Of ", " of ") for n in close}))
        raise ValueError('"{}" is not a trap or hazard in {}.{}'.format(
            " ".join(args.name), SOURCE[args.rules], " Closest: {}.".format(found) if found else ""))
    item = names[wanted]
    head, text = [item["name"], "Source: {}, page {}".format(SOURCE[args.rules], item["page"])], item["text"]
    if "kind" in item:
        head.append(item["kind"].capitalize())
    if "scales" in item:
        position = level_range(args.level)
        word = severity_at(item, position)
        if word:
            head.append("Severity: {} at {}".format(word, label(*RANGES[position])))
        else:
            head.append(LOW_LEVEL.format(item["severity"][0][1]))
        head += ["Trigger: " + item["trigger"], "Duration: " + item["duration"]]
        for values in item["scales"]:
            text = text.replace(values[0], values[position])
    return "\n".join(head + ["", text])


def build_parser():
    parser = cli.Parser(prog="trap.py", description=__doc__)
    commands = parser.add_subparsers(title="commands", metavar="command", required=True, parser_class=cli.Parser)
    for name, function, text in (
            ("numbers", numbers_command, "2014: save DC, attack bonus and damage for a level and danger"),
            ("examples", examples_command, "the traps in the SRD, for 2024 with their severity at a level"),
            ("hazards", hazards_command, "the natural hazards in the SRD"),
            ("show", show_command, "the full text of a trap or hazard, with the values for a level")):
        command = commands.add_parser(name, help=text)
        command.add_argument("--rules", required=True, choices=("2014", "2024"), help="rules version")
        if name != "hazards":
            command.add_argument("--level", required=name == "numbers", help="the characters' level, 1 to 20")
        if name == "numbers":
            command.add_argument("--danger", required=True, choices=("setback", "dangerous", "deadly"))
        if name == "show":
            command.add_argument("name", nargs="+")
        command.set_defaults(command=function)
    cli.add_dice(commands)
    return parser


def run(args):
    return cli.run(build_parser(), args)


if __name__ == "__main__":
    cli.main(build_parser())
