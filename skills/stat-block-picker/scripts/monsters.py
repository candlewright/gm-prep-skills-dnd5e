#!/usr/bin/env python3
"""Looks up D&D 5e SRD monsters and dice. Uses no network and writes no files."""
import sys

sys.dont_write_bytecode = True

import lookup  # noqa: E402


def build_parser():
    parser = lookup.Parser(prog="monsters.py", description=__doc__)
    lookup.add_commands(parser.add_subparsers(title="commands", metavar="command", required=True, parser_class=lookup.Parser))
    return parser


if __name__ == "__main__":
    lookup.main(build_parser())
