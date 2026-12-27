"""Finds the monsters in the text of SRD 5.2.1."""
import re

from common import GROUPS, HEADINGS, SIZE, ParseError, break_before, field, join_wrapped, number, read_lines

NOT_MONSTERS = {"Avatar of Death", "Giant Fly", "Animated Object", "Draconic Spirit", "Giant Insect",
                "Otherworldly Steed"}
TYPE = re.compile(r"^({0}(?: or {0})?) ([A-Z][^,(]*(?:\([^)]*\))?), (.+)$".format(SIZE))
LABELS = ("Skills", "Vulnerabilities", "Resistances", "Immunities", "Gear", "Senses", "Languages", "CR")
ABILITIES = ("Str", "Dex", "Con", "Int", "Wis", "Cha")
# pdftotext joins words that were hyphenated at a line end. These are compounds.
COMPOUNDS = ((r"\b(\d+)-?foot(wide|long|radius|high|deep|tall|diameter)?\b", lambda m: "-".join(filter(None, (m[1], "foot", m[2])))),
             (r"foot- wide", "foot-wide"), (r"ShapeShift", "Shape-Shift"), (r"(?<=[a-z])- (?=[a-z])", ""))
ONE_SPEED = r"(?:[A-Z][a-z]+ (?:or [A-Z][a-z]+ )?)?\d+ ft\.(?: \([^)]*\))?"


def starts(lines):
    for i in range(1, len(lines)):
        if TYPE.match(lines[i][1]) and any(re.match(r"AC \d", t) for _, t in lines[i + 1:i + 6]):
            yield i


def mend(text):
    for pattern, replacement in COMPOUNDS:
        text = re.sub(pattern, replacement, text)
    return text


def signed(text):
    return int(text.replace("\u2212", "-"))


def assign(scores, values):
    """Pair up modifiers and saves, printed either pair by pair or all modifiers first."""
    n = len(scores)
    orders = [list(zip(values[::2], values[1::2])), list(zip(values[:n], values[n:]))]
    fits = [o for o in orders if [signed(m) for m, _ in o] == [(s - 10) // 2 for s in scores]]
    if not fits or fits[0] != fits[-1]:
        raise ParseError("modifiers do not fit the scores {}: {}".format(scores, " ".join(values)))
    return fits[0]


def abilities(text):
    """Take the ability scores out of the header. Some blocks list a column's modifiers after its scores."""
    found, bare = {}, []
    for match in re.finditer(r"\b({}) (\d+)( [+\u2212]\d+ [+\u2212]\d+(?! ?[+\u2212\d]))?".format("|".join(ABILITIES)), text):
        found[match.group(1)] = [match.group(2), (match.group(3) or "").strip()]
        if not match.group(3):
            bare.append(match.group(1))
        text = text.replace(match.group(), " ", 1)
    if bare:
        column = field(r"(?:(?<= )|^)[+\u2212]\d+(?: [+\u2212]\d+){%d}(?= |$)" % (2 * len(bare) - 1), text, "modifiers")
        for ability, pair in zip(bare, assign([int(found[a][0]) for a in bare], column.group().split())):
            found[ability][1] = " ".join(pair)
        text = text.replace(column.group(), " ", 1)
    scores = []
    for ability in ABILITIES:
        if ability not in found:
            raise ParseError("no " + ability)
        score, modifiers = found[ability]
        if signed(modifiers.split()[0]) != (int(score) - 10) // 2:
            raise ParseError("wrong modifier for " + ability)
        scores.append("{} {} {}".format(ability, score, modifiers))
    return scores, text


def parse_block(name, page, lines):
    kind = TYPE.match(lines[0])
    first = next((i for i, t in enumerate(lines) if t in HEADINGS), len(lines))
    header = " ".join(t for t in lines[1:first] if t != "MOD SAVE")
    ac = field(r"AC (\d+)", header, "armor class")
    hp = field(r"HP (\d+) \(([^)]+)\)", header, "hit points")
    speed = field(r"Speed {0}(?:, {0})*".format(ONE_SPEED), header, "speed")
    initiative = field(r"Initiative ([+\u2212]\d+ \(\d+\))", header, "initiative")
    cr = field(r"CR ([\d/]+) \(([^)]*)\)", header, "CR")
    xp = field(r"XP ([\d,]+)|([\d,]+) XP", cr.group(2), "XP")
    lair = re.search(r"or ([\d,]+) in lair", cr.group(2))
    rest = header
    for match in (initiative, speed, hp, ac):
        rest = rest.replace(match.group(), " ", 1)
    scores, rest = abilities(rest)
    rest = re.sub(r"\s+", " ", rest).strip()
    if not re.match(r"(?:{}) ".format("|".join(LABELS)), rest):
        raise ParseError("unexpected header text: " + rest[:80])
    top = [kind.group(), "{} {}".format(ac.group(), initiative.group()), hp.group(), speed.group(),
           "Abilities (score, modifier, save): " + ", ".join(scores)]
    monster = {"name": name, "size": kind.group(1), "type": kind.group(2), "cr": cr.group(1),
               "xp": number(xp.group(1) or xp.group(2)), "ac": ac.group(1), "hp": int(hp.group(1)),
               "hp_formula": hp.group(2), "page": page,
               "text": mend("\n".join([name] + top + [break_before(rest, LABELS)] + join_wrapped(lines[first:])))}
    if lair:
        monster["lair_xp"] = number(lair.group(1))
    return monster


def parse(text):
    lines = read_lines(text)
    begins = list(starts(lines))
    names = {lines[i - 1][1] for i in begins}
    monsters, errors = [], []
    for i, following in zip(begins, begins[1:] + [len(lines) + 1]):
        name, page = lines[i - 1][1], lines[i - 1][0]
        if name in NOT_MONSTERS:
            continue
        block = [t for _, t in lines[i:following - 1]]
        # The heading above the next name is not part of this block.
        while block and (block[-1] in names or block[-1] in GROUPS):
            block.pop()
        try:
            monsters.append(parse_block(name, page, block))
        except ParseError as error:
            errors.append("{} (page {}): {}".format(name, page, error))
    return monsters, errors
