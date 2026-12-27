"""The command-line parts that the skills share."""
import argparse
import contextlib
import io
import sys

from dice import roll_range, srd_average


class Parser(argparse.ArgumentParser):
    """An argument parser that raises a one-line error instead of leaving the program."""

    def error(self, message):
        raise ValueError("{}. Use --help to see how.".format(" ".join(message.split())))


def run(parser, args):
    """Return (exit code, output, error)."""
    printed = io.StringIO()
    try:
        with contextlib.redirect_stdout(printed):
            parsed = parser.parse_args(args or ["--help"])
        return 0, parsed.command(parsed) + "\n", ""
    except SystemExit:
        return 0, printed.getvalue(), ""
    except ValueError as error:
        return 1, "", "Error: {}\n".format(error)


def main(parser):
    code, out, err = run(parser, sys.argv[1:])
    for stream, text in ((sys.stdout, out), (sys.stderr, err)):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
        stream.write(text)
    sys.exit(code)


def add_dice(commands):
    dice = commands.add_parser("dice", help="minimum, average and maximum of dice")
    dice.add_argument("expression", nargs="+", help='such as "2d6+3"')
    dice.set_defaults(command=dice_command)


def dice_command(args):
    expression = " ".join(args.expression)
    low, average, high = roll_range(expression)
    exact = "{:.1f}".format(float(average)) if average.denominator > 1 else str(average)
    return "{}: minimum {}, average {}, maximum {}\nAverage as printed in a stat block: {}".format(
        expression, low, exact, high, srd_average(expression))
