"""The commands that look up monsters and dice: find, show and dice."""
from cli import Parser, add_dice, main, run  # noqa: F401
from srd_monsters import RULES, SENSES, SOURCE, SPEEDS, cr_value, find_by_name, load, search, senses, speeds


def add_rules(parser):
    parser.add_argument("--rules", required=True, choices=RULES, help="rules version")


def add_commands(commands):
    find = commands.add_parser("find", help="list the SRD monsters that match")
    add_rules(find)
    find.add_argument("--cr", help="a CR or a range, such as 2 or 1/4-3")
    find.add_argument("--type", help="creature type, such as undead")
    find.add_argument("--size", help="size, such as medium")
    find.add_argument("--text", help="words anywhere in the stat block, such as swim")
    find.add_argument("--speed", help="a way to move: " + ", ".join(SPEEDS))
    find.add_argument("--sense", help="a sense: " + ", ".join(SENSES))
    find.set_defaults(command=find_command)
    show = commands.add_parser("show", help="print one complete stat block")
    add_rules(show)
    show.add_argument("name", nargs="+")
    show.set_defaults(command=show_command)
    add_dice(commands)


def find_command(args):
    low = high = None
    if args.cr is not None:
        low, dash, high = (part.strip() for part in args.cr.partition("-"))
        high = high if dash else low
        if dash and (not low or not high or cr_value(low) > cr_value(high)):
            raise ValueError('"{}" is not a range of CRs. Write it like 1/4-3.'.format(args.cr))
    found = search(load(args.rules), low, high, args.type, args.size, args.text,
                   args.speed, args.sense)
    if not found:
        return "No monsters match in {}.".format(SOURCE[args.rules])
    lines = ["{} monsters match in {}:".format(len(found), SOURCE[args.rules])]
    for m in found:
        line = "{name}: {size} {type}, CR {cr}, {xp:,} XP, page {page}".format(**m)
        for kind, values in ((args.speed, speeds), (args.sense, senses)):
            if kind is not None:
                line += ", {} {} ft.".format(kind.lower(), values(m)[kind.lower()])
        lines.append(line)
    return "\n".join(lines)


def show_command(args):
    m = find_by_name(load(args.rules), " ".join(args.name))
    return "{}, page {}\n\n{}".format(SOURCE[args.rules], m["page"], m["text"])
