"""Loads and searches the SRD monsters. The two rules versions are never mixed."""
import difflib
import json
import re
from fractions import Fraction
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
RULES = ("2014", "2024")
SOURCE = {"2014": "SRD 5.1", "2024": "SRD 5.2.1"}
SPEEDS = ("walk", "burrow", "climb", "fly", "swim")
SENSES = ("blindsight", "darkvision", "tremorsense", "truesight")

XP_BY_CR = {
    "0": 10, "1/8": 25, "1/4": 50, "1/2": 100, "1": 200, "2": 450, "3": 700, "4": 1100,
    "5": 1800, "6": 2300, "7": 2900, "8": 3900, "9": 5000, "10": 5900, "11": 7200,
    "12": 8400, "13": 10000, "14": 11500, "15": 13000, "16": 15000, "17": 18000,
    "18": 20000, "19": 22000, "20": 25000, "21": 33000, "22": 41000, "23": 50000,
    "24": 62000, "25": 75000, "26": 90000, "27": 105000, "28": 120000, "29": 135000,
    "30": 155000,
}


def cr_value(cr):
    if cr not in XP_BY_CR:
        raise ValueError('"{}" is not a CR. Use 0, 1/8, 1/4, 1/2 or 1 to 30.'.format(cr))
    return Fraction(cr)


def load(rules):
    if rules not in RULES:
        raise ValueError("The rules must be 2014 or 2024.")
    files = sorted(DATA.glob("monsters-{}-*.json".format(rules)))
    if not files:
        raise ValueError("The monster data for {} is missing.".format(rules))
    monsters = []
    for file in files:
        monsters.extend(json.loads(file.read_text(encoding="utf-8")))
    return monsters


def find_by_name(monsters, name):
    wanted = name.strip().lower()
    names = {m["name"].lower(): m for m in monsters}
    if wanted in names:
        return names[wanted]
    close = difflib.get_close_matches(wanted, names, n=3, cutoff=0.5)
    hint = " Closest: {}.".format("; ".join(names[c]["name"] for c in close)) if close else ""
    raise ValueError('No monster named "{}" in this SRD.{}'.format(name.strip(), hint))


def _line(monster, start):
    return next((line for line in monster["text"].split("\n") if line.startswith(start + " ")), "").lower()


def speeds(monster):
    """Read {"walk": 30, "climb": 20} from the Speed line. A walking speed in another form is left out."""
    line = _line(monster, "Speed")
    found = {"walk": int(value) for value in re.findall(r"^speed (\d+) ft\.", line)}
    for first, second, value in re.findall(r"(burrow|climb|fly|swim)(?: or (burrow|climb|fly|swim))? (\d+) ft\.", line):
        for kind in filter(None, (first, second)):
            found[kind] = int(value)
    return found


def senses(monster):
    """Read {"darkvision": 60} from the Senses line."""
    pattern = "({}) (\\d+) ft".format("|".join(SENSES))
    return {kind: int(value) for kind, value in re.findall(pattern, _line(monster, "Senses"))}


def search(monsters, cr_min=None, cr_max=None, type=None, size=None, text=None, speed=None, sense=None):
    for wanted, known in ((speed, SPEEDS), (sense, SENSES)):
        if wanted is not None and wanted.lower() not in known:
            raise ValueError('"{}" is not one of: {}.'.format(wanted, ", ".join(known)))
    low = cr_value(cr_min) if cr_min is not None else None
    high = cr_value(cr_max) if cr_max is not None else None

    def has(value, wanted):
        return wanted is None or wanted.lower() in value.lower()

    found = [
        m for m in monsters
        if (low is None or cr_value(m["cr"]) >= low)
        and (high is None or cr_value(m["cr"]) <= high)
        and has(m["type"], type) and has(m["size"], size) and has(m["text"], text)
        and (speed is None or speeds(m).get(speed.lower(), 0) > 0)
        and (sense is None or senses(m).get(sense.lower(), 0) > 0)
    ]
    return sorted(found, key=lambda m: (cr_value(m["cr"]), m["name"].lower()))
