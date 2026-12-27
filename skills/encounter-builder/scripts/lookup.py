"""The commands that look up monsters and dice: find, show and dice."""
import argparse

from dice import roll_range, srd_average
from srd_monsters import RULES, SOURCE, cr_value, find_by_name, load, search


class Parser(argparse.ArgumentParser):
    """An argument parser that raises a one-line error instead of leaving the program."""

    def error(self, message):
        raise ValueError("{}. Use --help to see how.".format(" ".join(message.split())))


def add_rules(parser):
    parser.add_argument("--rules", required=True, choices=RULES, help="rules version")


def add_commands(commands):
    find = commands.add_parser("find", help="list the SRD monsters that match")
    add_rules(find)
    find.add_argument("--cr", help="a CR or a range, such as 2 or 1/4-3")
    find.add_argument("--type", help="creature type, such as undead")
    find.add_argument("--size", help="size, such as medium")
    find.add_argument("--text", help="words anywhere in the stat block, such as swim")
    find.set_defaults(command=find_command)
    show = commands.add_parser("show", help="print one complete stat block")
    add_rules(show)
    show.add_argument("name", nargs="+")
    show.set_defaults(command=show_command)
    dice = commands.add_parser("dice", help="minimum, average and maximum of dice")
    dice.add_argument("expression", nargs="+", help='such as "2d6+3"')
    dice.set_defaults(command=dice_command)


def find_command(args):
    low = high = None
    if args.cr is not None:
        low, dash, high = (part.strip() for part in args.cr.partition("-"))
        high = high if dash else low
        if dash and (not low or not high or cr_value(low) > cr_value(high)):
            raise ValueError('"{}" is not a range of CRs. Write it like 1/4-3.'.format(args.cr))
    found = search(load(args.rules), low, high, args.type, args.size, args.text)
    if not found:
        return "No monsters match in {}.".format(SOURCE[args.rules])
    lines = ["{} monsters match in {}:".format(len(found), SOURCE[args.rules])]
    for m in found:
        lines.append("{name}: {size} {type}, CR {cr}, {xp:,} XP, page {page}".format(**m))
    return "\n".join(lines)


def show_command(args):
    m = find_by_name(load(args.rules), " ".join(args.name))
    return "{}, page {}\n\n{}".format(SOURCE[args.rules], m["page"], m["text"])


def dice_command(args):
    expression = " ".join(args.expression)
    low, average, high = roll_range(expression)
    exact = "{:.1f}".format(float(average)) if average.denominator > 1 else str(average)
    return "{}: minimum {}, average {}, maximum {}\nAverage as printed in a stat block: {}".format(
        expression, low, exact, high, srd_average(expression))
