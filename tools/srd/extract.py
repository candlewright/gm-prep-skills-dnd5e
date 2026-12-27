"""Writes the monster data of the skills from the official SRD PDFs. Run by hand by the maintainer.

    python tools/srd/extract.py <work folder outside the repository>

Needs pdftotext. Nothing is written unless every monster has every field.
"""
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import parse_2014
import parse_2024

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "skills" / "encounter-builder" / "data"
LIMIT = 230 * 1024
SOURCES = {
    "2014": ("https://media.wizards.com/2023/downloads/dnd/SRD_CC_v5.1.pdf",
             "2504d2a0abb0a4d491a939be4f17910a2dde0312570ab8d208080225ccf0a1f0", parse_2014),
    "2024": ("https://media.dndbeyond.com/compendium-images/srd/5.2/SRD_CC_v5.2.1.pdf",
             "8974902d109d6e63672d7c490bde9ccf052410503d9cfa768237154fbc5e3d87", parse_2024),
}


def pdf_text(work, rules, url, digest):
    pdf = work / "srd-{}.pdf".format(rules)
    if not pdf.exists():
        with urllib.request.urlopen(url) as response:
            pdf.write_bytes(response.read())
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != digest:
        sys.exit("{} is not the expected file. Compare it with the pinned version first.".format(pdf))
    out = work / "srd-{}.txt".format(rules)
    subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), str(out)], check=True, stderr=subprocess.DEVNULL)
    # newline="" keeps the lone carriage returns of SRD 5.1 from becoming line breaks.
    with open(out, encoding="utf-8", newline="") as file:
        return file.read()


def correct(text, rules):
    for c in json.loads(Path(__file__).with_name("corrections.json").read_text(encoding="utf-8")):
        if c["rules"] == rules:
            if text.count(c["find"]) != 1:
                sys.exit("The correction for {} does not match exactly once.".format(c["name"]))
            text = text.replace(c["find"], c["replace"])
    return text


def split(monsters):
    """Lay out one monster per line and start a new file before one gets too large."""
    files, size = [[]], 0
    for monster in monsters:
        line = json.dumps(monster, ensure_ascii=False)
        length = len(line.encode("utf-8")) + 2
        if size + length > LIMIT:
            files.append([])
            size = 0
        files[-1].append(line)
        size += length
    return ["[\n" + ",\n".join(lines) + "\n]\n" for lines in files]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    work = Path(sys.argv[1])
    work.mkdir(parents=True, exist_ok=True)
    result, problems = {}, []
    for rules, (url, digest, parser) in SOURCES.items():
        monsters, errors = parser.parse(correct(pdf_text(work, rules, url, digest), rules))
        problems.extend("{}: {}".format(rules, e) for e in errors)
        result[rules] = sorted(monsters, key=lambda m: m["name"].lower())
    if problems:
        sys.exit("\n".join(problems))
    DATA.mkdir(parents=True, exist_ok=True)
    for old in DATA.glob("monsters-*.json"):
        old.unlink()
    for rules, monsters in result.items():
        for n, content in enumerate(split(monsters), 1):
            (DATA / "monsters-{}-{}.json".format(rules, n)).write_bytes(content.encode("utf-8"))
        print("{}: {} monsters".format(rules, len(monsters)))


if __name__ == "__main__":
    main()
