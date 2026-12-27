"""Averages of dice expressions such as 2d6+3."""
import re
from fractions import Fraction

_TERM = re.compile(r"([+-])(?:(\d*)d(\d+)|(\d+))")


def roll_range(expression):
    """Return (minimum, exact average, maximum)."""
    text = re.sub(r"\s+", "", expression).replace("\u2212", "-").lower()
    if text[:1] not in ("+", "-"):
        text = "+" + text
    low, average, high, position = 0, Fraction(0), 0, 0
    for match in _TERM.finditer(text):
        if match.start() != position:
            break
        position = match.end()
        sign, count, sides, number = match.groups()
        if number is not None:
            a = b = int(number)
        else:
            a = int(count or 1)
            b = a * int(sides)
            if not a or not b:
                break
        if sign == "-":
            a, b = -b, -a
        low, average, high = low + a, average + Fraction(a + b, 2), high + b
    else:
        if position == len(text) and position:
            return low, average, high
    raise ValueError('"{}" is not a dice expression such as 2d6+3'.format(expression))


def srd_average(expression):
    """The average as a stat block prints it: rounded down, at least 1."""
    average = roll_range(expression)[1]
    return max(1, average.numerator // average.denominator)
