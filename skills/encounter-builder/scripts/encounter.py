#!/usr/bin/env python3
"""Rates D&D 5e encounters and looks up SRD monsters. Uses no network and writes no files."""
import contextlib
import io
import re
import sys
from fractions import Fraction

sys.dont_write_bytecode = True

import lookup  # noqa: E402
from difficulty import Entry, as_number, budget_2014, budget_2024, check_party, rate_2014, rate_2024  # noqa: E402
from srd_monsters import SOURCE, XP_BY_CR, cr_value, find_by_name, load  # noqa: E402

METHOD_2014 = "Rated with the A5E SRD method; SRD 5.1 has no encounter-building rules."
METHOD_2024 = "Rated with the XP budgets of SRD 5.2.1, pages 202-203."


def parse_party(text):
    try:
        party = [int(level) for level in text.split(",")]
    except ValueError:
        raise ValueError("Give the party as levels separated by commas, such as 3,3,3,4.") from None
    check_party(party)
    return party


def parse_monsters(text, rules):
    """Read "2 Ghoul, 1 Drowned [CR 1/2]". Return entries, a remark on each, and notes on lairs."""
    entries, remarks, lairs, monsters = [], [], [], load(rules)
    # Only a comma before a number starts a new item: some SRD 5.1 names hold a comma.
    for item in re.split(r",\s*(?=\d+\s)", text.strip()):
        match = re.match(r"^(\d+)\s+([^\[\]]+?)\s*(?:\[([^\[\]]*)\])?$", item.strip())
        if not match or int(match.group(1)) < 1:
            raise ValueError('Cannot read "{}". Write a count and a name, such as "2 Ghoul, 1 Wight".'.format(item))
        count, name, mark = int(match.group(1)), match.group(2), match.group(3)
        own = re.match(r"^CR\s*(\S+)$", mark or "", re.I)
        if own:
            cr = own.group(1)
            cr_value(cr)
            entries.append(Entry(name, count, cr, XP_BY_CR[cr], None, name))
            remarks.append("CR from the GM's notes or files")
            continue
        m = find_by_name(monsters, name)
        xp, remark = m["xp"], "{}, page {}".format(SOURCE[rules], m["page"])
        if mark is not None:
            if mark.strip().lower() != "lair":
                raise ValueError('Unknown mark "[{}]". Use [lair] or [CR 1/2].'.format(mark))
            if "lair_xp" not in m:
                raise ValueError("{} has no lair XP value in {}.".format(m["name"], SOURCE[rules]))
            xp = m["lair_xp"]
            remark += ", in its lair"
        elif "lair_xp" in m:
            lairs.append("{} is worth {:,} XP in its lair. If the fight is there, write [lair] after its name."
                         .format(m["name"], m["lair_xp"]))
        entries.append(Entry(m["name"], count, m["cr"], xp, m["hp"], m["name"]))
        remarks.append(remark)
    return entries, remarks, lairs


def party_line(party):
    return "Party: {} characters, levels {}, total level {}".format(
        len(party), ", ".join(str(level) for level in party), sum(party))


def rate_command(args):
    party = parse_party(args.party)
    entries, remarks, lairs = parse_monsters(args.monsters, args.rules)
    lines = ["Rules: " + args.rules, party_line(party)]
    for e, remark in zip(entries, remarks):
        lines.append("{} x {}: CR {}, {:,} XP each ({})".format(e.count, e.name, e.cr, e.xp, remark))
    if args.rules == "2024":
        result, budget = rate_2024(party, entries), budget_2024(party)
        lines += ["Total XP: {:,}".format(result["xp"]), "Rating: " + result["rating"]]
        if result["rating"] == "Above High":
            lines.append("{:,} XP above the High budget of {:,}".format(result["xp"] - budget["high"], budget["high"]))
        else:
            limit = budget[result["rating"].lower()]
            lines.append("{:,} XP unspent of the {} budget of {:,}".format(
                limit - result["xp"], result["rating"], limit))
        lines += ["Note: " + note for note in result["notes"] + lairs]
        lines.append(METHOD_2024)
    else:
        result = rate_2014(party, entries)
        lines += ["Total XP: {:,}".format(sum(e.count * e.xp for e in entries)),
                  "Encounter CR: {}".format(as_number(result["encounter_cr"], 3)),
                  "Rating: " + result["rating"]]
        if result["warning"]:
            lines.append("Warning: " + result["warning"])
        lines.append(METHOD_2014)
    unknown = [e.name for e in entries if e.hp is None]
    known = [e.count * e.hp for e in entries if e.hp is not None]
    total = "Total hit points: {}".format(sum(known) if known else "not known")
    if unknown:
        total += ". This does not include {}, whose hit points are not in the SRD data".format(", ".join(unknown))
    lines.append(total)
    return "\n".join(lines)


def budget_command(args):
    party = parse_party(args.party)
    lines = ["Rules: " + args.rules, party_line(party)]
    if args.rules == "2024":
        for name, xp in budget_2024(party).items():
            lines.append("{}: up to {:,} XP".format(name.capitalize(), xp))
        lines.append(METHOD_2024)
        return "\n".join(lines)
    budget = budget_2014(party)
    for name, limit in budget["limits"].items():
        # Limits are inclusive, so they are rounded up here.
        up = Fraction(-((-limit * 100) // 1), 100)
        lines.append("{}: encounter CR from {}".format(name, as_number(up)))
    lines.append("Impossible as well: any single creature above CR {}".format(as_number(budget["max_single_cr"])))
    if budget["warning_total"] is not None:
        lines.append("Below level 5, a CR under 1 counts one step higher in the encounter CR: "
                     "0 as 1/8, 1/8 as 1/4, 1/4 as 1/2, 1/2 as 1.")
        lines.append("Might be deadly below level 5: CRs, without that step, that add up to above {}, "
                     "or one creature above CR {}".format(
                         as_number(budget["warning_total"]), as_number(budget["warning_single"])))
    lines.append(METHOD_2014)
    return "\n".join(lines)


def build_parser():
    parser = lookup.Parser(prog="encounter.py", description=__doc__)
    commands = parser.add_subparsers(title="commands", metavar="command", parser_class=lookup.Parser)
    for name, function, text in (("budget", budget_command, "limits of each difficulty for a party"),
                                 ("rate", rate_command, "difficulty of a group of monsters")):
        command = commands.add_parser(name, help=text)
        lookup.add_rules(command)
        command.add_argument("--party", required=True, help="character levels, such as 3,3,3,4")
        if name == "rate":
            command.add_argument("--monsters", required=True,
                                 help='such as "2 Ghoul, 1 Drowned [CR 1/2], 1 Lich [lair]"')
        command.set_defaults(command=function)
    lookup.add_commands(commands)
    return parser


def run(args):
    """Return (exit code, output, error)."""
    parser, printed = build_parser(), io.StringIO()
    try:
        with contextlib.redirect_stdout(printed):
            parsed = parser.parse_args(args or ["--help"])
        return 0, parsed.command(parsed) + "\n", ""
    except SystemExit:
        return 0, printed.getvalue(), ""
    except ValueError as error:
        return 1, "", "Error: {}\n".format(error)


def main():
    code, out, err = run(sys.argv[1:])
    for stream, text in ((sys.stdout, out), (sys.stderr, err)):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
        stream.write(text)
    sys.exit(code)


if __name__ == "__main__":
    main()
