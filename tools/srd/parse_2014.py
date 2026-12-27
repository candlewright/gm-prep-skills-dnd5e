"""Finds the monsters in the text of SRD 5.1."""
import re

from common import GROUPS, SIZE, ParseError, break_before, field, join_wrapped, number, read_lines

NOT_MONSTERS = {"Avatar of Death", "Giant Fly"}
TYPE = re.compile(r"^({0}) ([a-z][^,(]*(?:\([^)]*\))?), (.+?)(?= Armor Class |$)".format(SIZE))
LABELS = ("Hit Points", "Speed", "STR DEX CON INT WIS CHA", "Saving Throws", "Skills",
          "Damage Vulnerabilities", "Damage Resistances", "Damage Immunities",
          "Condition Immunities", "Senses", "Languages", "Challenge")
SECTION = re.compile(r"^(Legendary Actions|Actions|Reactions)(?: (?=[A-Z])|$)")
# A trait or action name in the middle of a line, such as "Tail. Melee Weapon Attack".
NAME = re.compile(r"(?<=[.)]) (?=[A-Z][\w\u2019'/-]*(?: (?:of|the|and|with|in|to|[A-Z][\w\u2019'/-]*)){0,5}"
                  r"(?: \([^)]*\))?\. [A-Z])")
GROUP = re.compile(r"^(?:Monsters \([A-Z]\)|Appendix .*|Nonplayer Characters|Customizing NPCs|Half-Dragon Template)$")


def starts(lines):
    for i in range(1, len(lines)):
        if TYPE.match(lines[i][1]) and any("Armor Class " in t for _, t in lines[i:i + 5]):
            yield i


def body_end(lines, begin, end):
    for i in range(begin, end):
        if GROUP.match(lines[i][1]) or lines[i][1] in GROUPS:
            return i
    return end


def parse_block(name, page, lines):
    text = " ".join(lines)
    challenge = field(r"Challenge ([\d/]+) \(([\d,]+) XP\)", text, "challenge")
    header, body = text[:challenge.end()], text[challenge.end():].strip()
    kind = TYPE.match(header)
    if not kind:
        raise ParseError("no type")
    armor = field(r"Armor Class (.+?) Hit Points", header, "armor class")
    hp = field(r"Hit Points (\d+) \(([^)]+)\)", header, "hit points")
    field(r"Speed \d", header, "speed")
    field(r"CHA(?: \d+ \([+\u2212]\d+\)){6}", header, "abilities")
    # The body is rebuilt from the lines, so that section headings stay on their own line.
    seen, rest = "", []
    for line in lines:
        if len(seen) >= challenge.end():
            rest.append(line)
        else:
            seen = (seen + " " + line).strip()
            if len(seen) > challenge.end():
                rest.append(seen[challenge.end():].strip())
    out = []
    for line in rest:
        section = SECTION.match(line)
        if section:
            out.append(section.group(1))
            line = line[section.end():]
        if line:
            out.append(line)
    body_lines = []
    for line in join_wrapped(out):
        body_lines.extend(NAME.sub("\n", line).split("\n"))
    if re.sub(r"\s", "", "".join(body_lines)) != re.sub(r"\s", "", body):
        raise ParseError("text lost while splitting")
    header = break_before(header.replace(" Armor Class ", "\nArmor Class ", 1), LABELS)
    return {"name": name, "size": kind.group(1), "type": kind.group(2), "cr": challenge.group(1),
            "xp": number(challenge.group(2)), "ac": armor.group(1), "hp": int(hp.group(1)),
            "hp_formula": hp.group(2), "page": page,
            "text": "\n".join([name, header] + body_lines)}


def parse(text):
    lines = read_lines(text)
    begins = [i for i in starts(lines) if lines[i - 1][1] != "Medium Armor"]
    monsters, errors = [], []
    for i, following in zip(begins, begins[1:] + [len(lines) + 1]):
        name, page = lines[i - 1][1], lines[i - 1][0]
        if name in NOT_MONSTERS:
            continue
        end = body_end(lines, i, following - 1)
        try:
            monsters.append(parse_block(name, page, [t for _, t in lines[i:end]]))
        except ParseError as error:
            errors.append("{} (page {}): {}".format(name, page, error))
    return monsters, errors
