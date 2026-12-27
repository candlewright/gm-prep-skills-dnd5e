"""Writes the traps and hazards of trap-and-hazard-maker from the official SRD PDFs. Run by hand by the maintainer.

    python tools/srd/extract_traps.py <work folder outside the repository>

Needs pdftotext. Nothing is written if a heading, a value or a cell of a table is not where it should be.
"""
import json
import re
import sys
from pathlib import Path

from common import read_lines
from extract import ROOT, SOURCES, correct, pdf_text

DATA = ROOT / "skills" / "trap-and-hazard-maker" / "data"
RANGES = ("1\u20134", "5\u201310", "11\u201316", "17\u201320")
PITS = ("Simple Pit", "Hidden Pit", "Locking Pit", "Spiked Pit")
# 2024: the values that "At Higher Levels" scales, as the text prints them for each range of levels.
SCALES = {
    "Collapsing Roof": [["DC 13", "DC 15", "DC 17", "DC 19"], ["11 (2d10)", "22 (4d10)", "55 (10d10)", "99 (18d10)"]],
    "Falling Net": [["DC 10", "DC 12", "DC 14", "DC 16"]],
    "Fire-Casting Statue": [["15-foot Cone", "30-foot Cone", "60-foot Cone", "120-foot Cone"],
                            ["11 (2d10)", "22 (4d10)", "55 (10d10)", "99 (18d10)"]],
    "Hidden Pit": [["10-foot-deep", "30-foot-deep", "60-foot-deep", "120-foot-deep"],
                   ["3 (1d6)", "10 (3d6)", "21 (6d6)", "42 (12d6)"]],
    "Poisoned Darts": [["3 (1d6)", "7 (2d6)", "14 (4d6)", "24 (7d6)"]],
    "Poisoned Needle": [["DC 11", "DC 13", "DC 15", "DC 17"], ["5 (1d10)", "11 (2d10)", "22 (4d10)", "55 (10d10)"]],
    "Spiked Pit": [["10-foot-deep", "30-foot-deep", "60-foot-deep", "120-foot-deep"],
                   ["3 (1d6)", "10 (3d6)", "21 (6d6)", "42 (12d6)"], ["9 (2d8)", "13 (3d8)", "36 (8d8)", "58 (13d8)"]],
    "Rolling Stone": [],
}
TRAPS_2014 = ("Collapsing Roof", "Falling Net", "Fire-Breathing Statue", "Pits", "Poison Darts", "Poison Needle",
              "Rolling Sphere", "Sphere of Annihilation")
EFFECTS = ("Deep Water", "Extreme Cold", "Extreme Heat", "Frigid Water", "Heavy Precipitation", "High Altitude",
           "Slippery Ice", "Strong Wind", "Thin Ice")
# Name in the rules glossary, and the heading after it.
GLOSSARY = (("Burning", "Burrow Speed"), ("Dehydration", "Water Needs per Day"), ("Falling", "Flying"),
            ("Malnutrition", "Food Needs per Day"), ("Suffocation", "Surprise"))
NEEDS = {
    "Dehydration": ("Water Needs per Day", "Water", "gallon"),
    "Malnutrition": ("Food Needs per Day", "Food", "pound"),
}
SIZES = ("Tiny", "Small", "Medium", "Large", "Huge", "Gargantuan")


def fail(message):
    sys.exit("Nothing written: " + message)


def section(lines, start, end, first_page, last_page):
    """The lines between two headings, which have to be on the given pages."""
    at = [i for i, (page, line) in enumerate(lines) if line == start and first_page <= page <= last_page]
    if len(at) != 1:
        fail("{} matches {} times".format(start, len(at)))
    for i in range(at[0] + 1, len(lines)):
        if lines[i][1] == end:
            return lines[at[0]][0], [line for _, line in lines[at[0] + 1:i]]
    fail("no {} after {}".format(end, start))


def join(lines):
    """Join a line to the one before it when a sentence runs on."""
    out = []
    for line in lines:
        if out and not re.search(r"[.)\u201d]$", out[-1]):
            out[-1] += " " + line
        elif out and line[0].islower():
            out[-1] += " " + line
        else:
            out.append(line)
    return out


def traps_2014(lines):
    out = []
    for name, after in zip(TRAPS_2014, TRAPS_2014[1:] + ("Diseases",)):
        page, body = section(lines, name, after, 196, 199)
        if body[0] not in ("Mechanical trap", "Magic trap"):
            fail(name + " has no kind")
        text = "\n".join(join(body[1:]))
        entry = {"name": name, "page": page, "kind": body[0].lower(), "text": text}
        if name == "Pits":
            for pit in PITS:
                if text.count(" {0}. ".format(pit)) != 1:
                    fail("Pits has no single " + pit)
                text = text.replace(" {0}. ".format(pit), "\n{0}. ".format(pit))
            entry.update(text=text, parts=list(PITS))
        out.append(entry)
    return out


def traps_2024(lines, raw):
    names = sorted(SCALES)
    out = []
    for name, after in zip(names, names[1:] + ["Combat Encounters"]):
        page, body = section(lines, name, after, 199, 202)
        severity = [[word.lower(), int(low), int(high)] for word, low, high in
                    re.findall(r"(Deadly|Nuisance) Trap \(Levels (\d+)\u2013(\d+)\)", body[0])]
        if not severity:
            fail(name + " has no severity")
        head = " ".join(body[1:])
        match = re.match(r"Trigger: (.+?) Duration: (.+)", head)
        rest = [i for i, line in enumerate(body) if line.startswith(("Duration: ", "Trigger: "))]
        duration = re.search(r"Duration: (.+)", " ".join(body[1:rest[-1] + 1]))[1]
        body = body[rest[-1] + 1:]
        if body[0][0].islower():
            duration, body = duration + " " + body[0], body[1:]
        text = join(body)
        scaled = [i for i, line in enumerate(text) if line.startswith("At Higher Levels. ")]
        if bool(scaled) != bool(SCALES[name]) or not match:
            fail(name + " scales differently, or has no trigger")
        kept = "\n".join(text[:scaled[0]] if scaled else text)
        # Numbers that stand alone in a cell are dropped with the page numbers, so look in the raw text.
        start = raw.index("At Higher Levels.", raw.index("\n" + name + "\n", raw.index("\nExample Traps\n"))) if scaled else 0
        table = raw[start:start + 900]
        for values in SCALES[name]:
            if values[0] not in kept:
                fail("{} has no {}".format(name, values[0]))
            for value in values[1:]:
                cell = value.replace("-foot-deep", " feet")
                if cell not in table and not re.search(r"\n{}\n".format(cell.replace("DC ", "")), table):
                    fail("{} has no {} in its table".format(name, value))
        out.append({"name": name, "page": page, "severity": severity, "trigger": match[1], "duration": duration,
                    "text": kept, "scales": SCALES[name]})
    return out


def needs_table(name, raw):
    """The table of needs by size, printed in two halves."""
    title, column, unit = NEEDS[name]
    start = raw.index("\n" + title + "\n")
    text = re.sub(r"\s+", " ", raw[start:start + 400])
    rows = re.findall(r"({}) (\d+(?:/\d+)? {}s?)\b".format("|".join(SIZES), unit), text)
    if [size for size, _ in rows] != list(SIZES):
        fail("the table of {} reads {}".format(name, rows))
    return "\n".join([title] + ["{}: {}".format(*row) for row in rows])


def hazards_2024(lines, raw):
    out = []
    for name, after in GLOSSARY:
        page, body = section(lines, name + " [Hazard]", after, 178, 189)
        text = "\n".join(join(body))
        out.append({"name": name, "page": page, "text": text + ("\n" + needs_table(name, raw) if name in NEEDS else "")})
    for name, after in zip(EFFECTS, EFFECTS[1:] + ("Fear and Mental Stress",)):
        page, body = section(lines, name, after, 195, 196)
        out.append({"name": name, "page": page, "text": "\n".join(join(body))})
    return out


def table_2014(lines):
    """The two tables on page 196."""
    text = "\n".join(line for page, line in lines if page == 196)
    row = lambda pattern: re.search(pattern, text)  # noqa: E731
    dc = row(r"Save DC (\d+\u2013\d+) (\d+\u2013\d+) (\d+\u2013\d+)\n")
    bonus = row(r"Attack Bonus (\+\d+ to \+\d+) (\+\d+ to \+\d+) (\+\d+ to \+\d+)\n")
    if not dc or not bonus:
        fail("no table of save DCs and attack bonuses")
    out = {}
    for i, danger in enumerate(("Setback", "Dangerous", "Deadly"), 1):
        dice = row(danger + r" (\d+d10) (\d+d10) (\d+d10) (\d+d10)\n")
        if not dice:
            fail("no damage for " + danger)
        out[danger.lower()] = {"dc": dc[i], "attack": bonus[i], "damage": dict(zip(RANGES, dice.groups()))}
    return {"page": 196, "danger": out}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    work, result = Path(sys.argv[1]), {}
    work.mkdir(parents=True, exist_ok=True)
    for rules, (url, digest, _) in SOURCES.items():
        raw = correct(pdf_text(work, rules, url, digest), rules)
        lines = read_lines(raw)
        if rules == "2014":
            falling, suffocating = section(lines, "Falling", "Suffocating", 86, 86), section(
                lines, "Suffocating", "Vision and Light", 86, 86)
            result[rules] = {"table": table_2014(lines), "traps": traps_2014(lines), "hazards": [
                {"name": name, "page": page, "text": "\n".join(join(body))}
                for name, (page, body) in (("Falling", falling), ("Suffocating", suffocating))]}
        else:
            raw = "\n" + "\n".join(line.strip() for line in raw.replace("\f", "\n").split("\n") if line.strip())
            result[rules] = {"traps": traps_2024(lines, raw), "hazards": hazards_2024(lines, raw)}
    DATA.mkdir(parents=True, exist_ok=True)
    for rules, content in result.items():
        text = json.dumps(content, ensure_ascii=False, indent=1) + "\n"
        (DATA / "traps-{}.json".format(rules)).write_bytes(text.encode("utf-8"))
        print("{}: {} traps, {} hazards".format(rules, len(content["traps"]), len(content["hazards"])))


if __name__ == "__main__":
    main()
