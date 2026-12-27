"""Encounter difficulty for the 2014 and the 2024 rules. Sources: see ATTRIBUTION.md."""
from collections import namedtuple
from fractions import Fraction

from srd_monsters import cr_value

# xp is for one creature. hp may be None. block is the stat block used.
Entry = namedtuple("Entry", "name count cr xp hp block")

# SRD 5.2.1, p. 202: XP Budget per Character (low, moderate, high) for levels 1 to 20.
BUDGET = (
    (50, 75, 100), (100, 150, 200), (150, 225, 400), (250, 375, 500), (500, 750, 1100),
    (600, 1000, 1400), (750, 1300, 1700), (1000, 1700, 2100), (1300, 2000, 2600), (1600, 2300, 3100),
    (1900, 2900, 4100), (2200, 3700, 4700), (2600, 4200, 5400), (2900, 4900, 6200), (3300, 5400, 7800),
    (3800, 6100, 9800), (4500, 7200, 11700), (5000, 8700, 14200), (5500, 10700, 17200), (6400, 13200, 22000),
)

# A5E SRD: the source says "approximately" 1/6, 1/3, 1/2 and 2/3, so each rating starts halfway.
RATIOS = (
    ("Easy", Fraction(1, 12)), ("Medium", Fraction(1, 4)), ("Hard", Fraction(5, 12)),
    ("Deadly", Fraction(7, 12)), ("Impossible", Fraction(1)),
)
STEP_UP = {"0": "1/8", "1/8": "1/4", "1/4": "1/2", "1/2": "1"}


def check_party(party):
    if not 1 <= len(party) <= 10:
        raise ValueError("Give the levels of 1 to 10 characters, such as 3,3,3,4.")
    for level in party:
        if not isinstance(level, int) or not 1 <= level <= 20:
            raise ValueError("Each character level must be a whole number from 1 to 20.")


def budget_2024(party):
    check_party(party)
    low, moderate, high = (sum(BUDGET[level - 1][i] for level in party) for i in range(3))
    return {"low": low, "moderate": moderate, "high": high}


def rate_2024(party, entries):
    budget = budget_2024(party)
    xp = sum(e.count * e.xp for e in entries)
    rating = next((name for name in ("Low", "Moderate", "High") if xp <= budget[name.lower()]), "Above High")
    notes = []
    if sum(e.count for e in entries) > 2 * len(party):
        notes.append("There are more than two creatures per character. Low-level characters can be overwhelmed.")
    strong = sorted({e.name for e in entries if cr_value(e.cr) > sum(party) // len(party)})
    if strong:
        notes.append("The CR is higher than the party's level, so one action may take out a character: {}."
                     .format("; ".join(strong)))
    if len({e.block for e in entries}) > 3:
        notes.append("There are more than three different stat blocks to run.")
    return {"rating": rating, "xp": xp, "notes": notes}


def _is_low_level(party):
    return sum(party) < 5 * len(party)


def budget_2014(party):
    check_party(party)
    total = sum(party)
    average = Fraction(total, len(party))
    low = _is_low_level(party)
    level = total // len(party)
    return {
        "limits": {name: ratio * total for name, ratio in RATIOS},
        "max_single_cr": average * Fraction(3, 2),
        "warning_total": Fraction(total, 4) if low else None,
        "warning_single": (Fraction(1, 2) if level == 1 else Fraction(level)) if low else None,
    }


def rate_2014(party, entries):
    budget = budget_2014(party)
    low = _is_low_level(party)
    encounter_cr = sum((e.count * cr_value(STEP_UP.get(e.cr, e.cr) if low else e.cr) for e in entries), Fraction(0))
    actual_cr = sum((e.count * cr_value(e.cr) for e in entries), Fraction(0))
    highest = max(cr_value(e.cr) for e in entries)
    rating = "Below Easy"
    for name, limit in budget["limits"].items():
        if encounter_cr >= limit:
            rating = name
    if highest > budget["max_single_cr"]:
        rating = "Impossible"
    warning = None
    if low:
        reasons = []
        if actual_cr > budget["warning_total"]:
            reasons.append("the CRs add up to {}, more than {}".format(
                as_number(actual_cr, 3), as_number(budget["warning_total"])))
        if highest > budget["warning_single"]:
            reasons.append("one creature has CR {}, more than {}".format(
                as_number(highest, 3), as_number(budget["warning_single"])))
        if reasons:
            warning = "This fight might be deadly for a party below level 5: {}.".format(" and ".join(reasons))
    return {"rating": rating, "encounter_cr": encounter_cr, "total_level": sum(party), "warning": warning}


def as_number(value, places=2):
    """A fraction as a plain number, rounded down so a limit is never overstated. CRs need 3 places."""
    scale = 10 ** places
    return "{:.{}f}".format(int(value * scale) / scale, places).rstrip("0").rstrip(".")
