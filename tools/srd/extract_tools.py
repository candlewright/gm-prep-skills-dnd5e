"""Writes which class gets which spell or feature at which level, from the official SRD PDFs. Run by hand by the maintainer.

    python tools/srd/extract_tools.py <work folder outside the repository>

Needs pdftotext. The result, tests/data/abilities-<version>.json, is what the tests compare the skills' lists with.
Nothing is written if a class, a list or a wanted feature is not where it should be.
"""
import json
import re
import sys
from pathlib import Path

from common import read_lines
from extract import ROOT, SOURCES, correct, pdf_text

DATA = ROOT / "tests" / "data"
CLASSES = ("Barbarian", "Bard", "Cleric", "Druid", "Fighter", "Monk", "Paladin", "Ranger", "Rogue", "Sorcerer",
           "Warlock", "Wizard")
SCHOOLS = "abjuration|conjuration|divination|enchantment|evocation|illusion|necromancy|transmutation"
HALF = ("Paladin", "Ranger")


def fail(message):
    sys.exit("Nothing written: " + message)


def character_level(rules, name, spell_level):
    """The first level at which a class can have a spell of that level."""
    if name not in HALF:
        return max(1, 2 * spell_level - 1)
    if spell_level == 1:
        return 2 if rules == "2014" else 1
    return 4 * spell_level - 3


def descriptions(lines, rules):
    """Every spell with its level, page and classes. SRD 5.1 names no classes there."""
    start = max(i for i, (_, line) in enumerate(lines) if line == "Spell Descriptions")
    old = re.compile(r"(?:(\d)(?:st|nd|rd|th)-level (?:{0})|(?:{0}) cantrip)( \(ritual\))?".format(SCHOOLS), re.I)
    new = re.compile(r"(?:Level (\d) (?:{0})|(?:{0}) Cantrip) \(([^)]+)\)".format(SCHOOLS), re.I)
    spells = {}
    for i in range(start + 1, len(lines) - 1):
        page, name = lines[i]
        match = (old if rules == "2014" else new).match(lines[i + 1][1])
        if match and len(name) < 45:
            classes = match[2].split(", ") if rules == "2024" else []
            spells[name.replace("\u2019", "'")] = {"level": int(match[1] or 0), "page": page, "classes": classes}
    return spells


def lists_2014(lines, spells):
    """Add the classes from the spell lists, in which the names of a level run on without a mark between them."""
    names = sorted(spells, key=len, reverse=True)
    level, name, text = None, None, {}
    begin = next(i for i, (_, line) in enumerate(lines) if line == "Spell Lists")
    end = next(i for i, (_, line) in enumerate(lines) if line == "Spell Descriptions" and i > begin)
    for _, line in lines[begin + 1:end]:
        heading = re.match(r"({}) Spells$".format("|".join(CLASSES)), line)
        digit = re.match(r"(?:Cantrips \(0 Level\)|(\d)(?:st|nd|rd|th) Level)$", line)
        if heading:
            name, level = heading[1], None
        elif digit:
            level = int(digit[1] or 0)
        elif level is not None:
            text[name, level] = text.get((name, level), "") + " " + line.replace("\u2019", "'")
    for (name, level), rest in text.items():
        rest = rest.strip()
        while rest:
            found = next((s for s in names if rest.lower().startswith(s.lower())), None)
            if not found:
                break
            if spells[found]["level"] != level:
                fail("{} is on the {} list at level {}".format(found, name, level))
            spells[found]["classes"].append(name)
            rest = rest[len(found):].strip()
        if rest and level is not None and not rest.startswith("Spell"):
            fail("cannot read the {} list, level {}: {}".format(name, level, rest[:60]))


def features_2014(lines):
    """Each heading in a class with its page, and its level if the text names one."""
    starts = [i for i, (_, line) in enumerate(lines) if line == "Class Features" and lines[i - 1][1] in CLASSES]
    if len(starts) != len(CLASSES):
        fail("{} classes in SRD 5.1".format(len(starts)))
    out = {}
    last = next(i for i, (_, line) in enumerate(lines) if line.startswith("Beyond 1st") and i > starts[-1])
    for name, start, end in zip(CLASSES, starts, starts[1:] + [last]):
        found = out.setdefault(name, {})
        for i in range(start, end - 1):
            page, line = lines[i]
            body = lines[i + 1][1]
            if re.match(r"[A-Z][^.:|]{2,38}$", line) and len(body) > 60:
                level = re.search(r"\b(\d+)(?:st|nd|rd|th) level", body[:160])
                found.setdefault(line.replace("\u2019", "'"), {"level": int(level[1]) if level else None, "page": page})
    return out


def features_2024(lines):
    starts = [next(i for i, (_, line) in enumerate(lines) if line == "Core {} Traits".format(c)) for c in CLASSES]
    last = next(i for i, (_, line) in enumerate(lines) if line == "Wizard Spell List")
    out = {}
    for name, start, end in zip(CLASSES, starts, starts[1:] + [last + 500]):
        for page, line in lines[start:end]:
            match = re.match(r"Level (\d+): (.{3,40})$", line)
            if match:
                out.setdefault(name, {}).setdefault(match[2].replace("\u2019", "'"), {"level": int(match[1]), "page": page})
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    work, result = Path(sys.argv[1]), {}
    work.mkdir(parents=True, exist_ok=True)
    for rules, (url, digest, _) in SOURCES.items():
        lines = read_lines(correct(pdf_text(work, rules, url, digest), rules))
        spells = descriptions(lines, rules)
        if rules == "2014":
            lists_2014(lines, spells)
        unlisted = [name for name, spell in spells.items() if not spell["classes"]]
        if unlisted:
            fail("no class has " + ", ".join(unlisted))
        table = {name: {"page": spell["page"], "classes": {
            c: character_level(rules, c, spell["level"]) for c in sorted(spell["classes"])}}
            for name, spell in sorted(spells.items())}
        result[rules] = {"spells": table, "features": features_2014(lines) if rules == "2014" else features_2024(lines)}
    DATA.mkdir(parents=True, exist_ok=True)
    for rules, content in result.items():
        text = ["{", ' "spells": {'] + [",\n".join("  {}: {}".format(json.dumps(k), json.dumps(v))
                                                    for k, v in content["spells"].items()), " },", ' "features": {']
        text += [",\n".join("  {}: {}".format(json.dumps(k), json.dumps(v)) for k, v in content["features"].items())]
        (DATA / "abilities-{}.json".format(rules)).write_bytes(("\n".join(text) + "\n }\n}\n").encode("utf-8"))
        print("{}: {} spells, {} features".format(rules, len(content["spells"]),
                                                  sum(len(f) for f in content["features"].values())))


if __name__ == "__main__":
    main()
