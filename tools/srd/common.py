"""Text handling shared by the two SRD parsers."""
import re

SIZE = r"(?:Tiny|Small|Medium|Large|Huge|Gargantuan)"
HEADINGS = ("Traits", "Actions", "Bonus Actions", "Reactions", "Legendary Actions")
FOOTER = re.compile(r"^(?:\d+ )?System Reference Document 5\.[12](?:\.1)?(?: \d+)?$|^\d{1,3}$")


class ParseError(ValueError):
    pass


def read_lines(text):
    """Return (page, line) pairs without footers and empty lines. A page is a position in the PDF."""
    out = []
    for page, chunk in enumerate(text.split("\f"), 1):
        # SRD 5.1 writes one hyphen as a run of hyphen, soft hyphen and U+2010.
        chunk = re.sub("[-\u00ad\u2010\u2011]*[\u2010\u2011][-\u00ad\u2010\u2011]*", "-", chunk.replace("\r", " "))
        chunk = chunk.replace("\u00ad", "")
        for line in chunk.split("\n"):
            line = re.sub(r"[ \t\u00a0]+", " ", line).strip()
            if line and not FOOTER.match(line):
                out.append((page, line))
    return out


# Headings of groups of monsters, printed above the first one. They belong to no block.
GROUPS = set("""Angels|Animated Objects|Awakened Plants|Azer|Bandits|Black Dragon|Black Dragons|Blue Dragon
Blue Dragons|Brass Dragon|Brass Dragons|Bronze Dragon|Bronze Dragons|Bugbears|Centaur|Copper Dragon|Copper Dragons
Crawling Claw|Cultists|Demons|Devils|Dinosaurs|Dragons, Chromatic|Dragons, Metallic|Elementals|Fungi|Genies|Ghouls
Giants|Gnoll|Goblins|Gold Dragon|Gold Dragons|Golems|Green Dragon|Green Dragons|Guards|Hags|Hobgoblins|Kobold
Lycanthropes|Mages|Mephits|Merfolk|Mummies|Nagas|Oozes|Pirates|Priests|Red Dragon|Red Dragons|Sahuagin
Silver Dragon|Silver Dragons|Skeletons|Sphinxes|Toughs|Vampires|Warriors|White Dragon|White Dragons|Zombies
Animals""".replace("\n", "|").split("|"))


def number(text):
    return int(text.replace(",", ""))


def field(pattern, text, what):
    match = re.search(pattern, text)
    if not match:
        raise ParseError("no " + what)
    return match


def break_before(text, labels):
    """Start a new line at each label of a stat block's header."""
    for label in labels:
        text = re.sub(r" (?={} )".format(re.escape(label)), "\n", text)
    return text


def join_wrapped(lines):
    """Join a line to the one before it when a sentence runs on, as at a page break."""
    out = []
    for line in lines:
        runs_on = out and out[-1] not in HEADINGS and line not in HEADINGS and (
            line[0].islower() or not re.search(r"[.:)\u201d]$", out[-1]))
        if runs_on:
            out[-1] += " " + line
        else:
            out.append(line)
    return out
