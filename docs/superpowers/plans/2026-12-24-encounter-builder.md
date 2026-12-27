# Encounter Builder Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **Gate:** do not start Task 1 until Antigravity has approved this plan and the spec.

**Goal:** Ship the `encounter-builder` skill: it reads a GM's notes and proposes one D&D 5e encounter, rated by a script, for the 2014 or the 2024 rules.

**Architecture:** Small Python modules in the skill's own `scripts/` folder: dice, monsters, difficulty, and a thin command line. Nothing is built. A separate maintainer tool extracts monsters from the official PDFs into committed JSON files, each under 240 KiB. `SKILL.md` tells the model how to read the notes and when to call the script.

**Tech Stack:** Python 3.9 or later with only its standard library, `unittest`, and `pdftotext` for the extractor only.

**Spec:** [2026-12-24-encounter-builder-design.md](../specs/2026-12-24-encounter-builder-design.md)

## Global Constraints

- Python 3.9 or later, standard library only, in the skill, the tests and the tools. No syntax newer than 3.9.
- A skill folder holds only `.md`, `.py` and `.json` files. Every file is under 256 KiB. The ZIP is under 500 KB, under 10 MB unpacked and under 100 files.
- `SKILL.md` never names a tool that belongs to one app.
- The marketplace is named `candlewright-dnd5e`. The plugin is named `gm-prep-skills-dnd5e`.
- `skills/encounter-builder/` works when copied out on its own. `SKILL.md` is under 500 lines; references are one level deep.
- Monsters and rules come only from SRD 5.1 and SRD 5.2.1. The 2014 difficulty method comes from the A5E SRD and The Lazy GM's Resource Document. Copy from the sources, never from memory.
- `5e-bits/5e-database` is for comparison only. Nothing is copied from it.
- The two rules versions are never combined. `--rules` has no default.
- The skill may read rulebooks the GM points to when it runs. Nothing from them enters the repository, including tests and examples.
- Never describe an encounter as balanced.
- PDFs, downloads and benchmark runs stay outside the repository.
- Every commit ends with the `Co-Authored-By` line in force for the session. Never push to `main`.

## Review Focus

1. **SRD 5.1 names with a comma,** such as "Elf, Drow": `--monsters` must not split them. (Task 4)
2. **Plurals,** such as "2 Ghouls": an error that suggests "Ghoul", never a silent match or a crash. (Task 4)
3. **Windows:** a skill folder whose path has spaces, and a terminal that is not UTF-8. The data still loads and nothing crashes on a character such as "−". (Task 4)
4. **A party on both sides of level 5,** such as 4,4,5,5: the average, 4.5, decides the low-level rules. (Task 3)
5. **Creatures worth 0 XP at CR 0:** their printed 0 XP is used, not the table's 10, and their CR still steps up for a low-level party. (Tasks 2 and 3)

## File Structure

```text
skills/encounter-builder/scripts/
  dice.py            averages of dice expressions
  srd_monsters.py    loading, lookup, search, CR and XP
  difficulty.py      budgets and ratings for both versions
  encounter.py       parses arguments, prints text
tests/
  test_dice.py, test_monsters.py, test_data.py, test_difficulty.py, test_cli.py, test_package.py
  support.py         puts the skill's scripts folder on sys.path
tools/srd/
  extract.py         downloads, checks hashes, writes the JSON
  parse_2014.py, parse_2024.py, corrections.json, test_parse.py
```

`dice.py` and `srd_monsters.py` stay free of difficulty rules, because `stat-block-picker` will carry copies of them.

---

### Task 1: Dice, and tests in CI

**Files:**
- Create: `skills/encounter-builder/scripts/dice.py`, `tests/support.py`, `tests/test_dice.py`
- Modify: `.github/workflows/ci.yml`, `.gitignore` (add `__pycache__/`)

**Interfaces:**
- Produces: `roll_range(expression: str) -> tuple` giving `(minimum, average, maximum)`, with the average exact as a `Fraction`; `srd_average(expression: str) -> int`, rounded down with a minimum of 1, as the SRDs print it. Both raise `ValueError` with a one-line message on bad input.

- [ ] **Step 1: Write the failing tests**

```python
def test_range(self):
    self.assertEqual(roll_range("2d6+3"), (5, 10, 15))
    self.assertEqual(roll_range("1d12"), (1, Fraction(13, 2), 12))
    self.assertEqual(roll_range("5d8 + 1d6 - 2"), (4, 24, 44))
    self.assertEqual(roll_range("1d4 \u2212 1"), (0, Fraction(3, 2), 3))
    self.assertEqual(roll_range("d6"), (1, Fraction(7, 2), 6))

def test_srd_average(self):
    self.assertEqual(srd_average("5d8"), 22)
    self.assertEqual(srd_average("1d4-3"), 1)

def test_bad_input(self):
    for bad in ["", "d", "2d", "2x6", "0d6", "2d0", "2d6+"]:
        with self.subTest(bad), self.assertRaises(ValueError):
            roll_range(bad)
```

- [ ] **Step 2:** Run `python -m unittest discover -s tests`. Expected: FAIL, no module `dice`.
- [ ] **Step 3: Implement `dice.py`.**
- [ ] **Step 4:** Run the same command. Expected: OK.
- [ ] **Step 5: Extend CI.** A second job, `tests`, with a matrix of `ubuntu-latest` and `windows-latest`, Python 3.9 and 3.13, runs that command. The folder `skills/encounter-builder/` has no `SKILL.md` until Task 5, so the validator step fails on the branch until then: do not push before Task 5.
- [ ] **Step 6:** Commit: `Add dice averages and run the tests in CI`.

---

### Task 2: Monster data

**Files:**
- Create: `skills/encounter-builder/scripts/srd_monsters.py`, `skills/encounter-builder/data/monsters-<version>-<n>.json`, `tests/test_monsters.py`, `tests/test_data.py`, everything in `tools/srd/`

**Interfaces:**
- Consumes: `srd_average`.
- Produces, in `srd_monsters.py`:
  - A monster is a `dict` with `name`, `size`, `type`, `cr` (text such as `"1/4"`), `xp`, `ac`, `hp`, `hp_formula`, `page`, `text`, and `lair_xp` where there is one.
  - `cr_value(cr: str) -> Fraction`: raises `ValueError` unless the CR is 0, 1/8, 1/4, 1/2 or 1 to 30.
  - `XP_BY_CR: dict`: the SRD's "Experience Points by Challenge Rating" table, with CR 0 as 10.
  - `load(rules: str) -> list`: `rules` is `"2014"` or `"2024"`; reads every `../data/monsters-<rules>-*.json` relative to the module's own file.
  - `find_by_name(monsters, name) -> dict`: ignores case; raises `ValueError` that lists up to three closest names (`difflib`).
  - `search(monsters, cr_min=None, cr_max=None, type=None, size=None, text=None) -> list`: sorted by CR, then name.

- [ ] **Step 1: Write the data tests,** run for both versions. Every data file is under 240 KiB, and:
  - 317 monsters for 2014 and 330 for 2024, with unique names, sorted by name.
  - Every field is present and not empty; `page` is within the PDF's page count.
  - Every `N (XdY ± Z)` in `text`, and `hp` with `hp_formula`, satisfies `srd_average`.
  - `xp` equals `XP_BY_CR[cr]`. Two exceptions: CR 0 may be 0 or 10, and the 2024 Archmage is 8,000.
  - 27 monsters in 2024 have `lair_xp`, each more than `xp`. None in 2014 has it.
  - `text` has no page footer ("System Reference Document"), and no other monster's name line followed by a size and type line.
  - Spot values: the Ghoul has CR 1, 200 XP, AC 12 and 22 (5d8) hit points in both. The 2024 Adult Red Dragon has 18,000 XP, and the 2024 Fire Giant 5,000.
- [ ] **Step 2: Write the lookup tests** against a small list made in the test: case is ignored; "Ghouls" raises and the message contains "Ghoul"; `search` with a CR range from 1/4 to 3 includes both ends; `text` matches inside the stat block.
- [ ] **Step 3:** Run the tests. Expected: FAIL, no module and no data.
- [ ] **Step 4: Implement `srd_monsters.py`.**
- [ ] **Step 5: Implement the extractor.** `python tools/srd/extract.py <work-folder>` downloads both PDFs to the work folder, stops if a SHA-256 differs from the spec, runs `pdftotext` without `-layout`, parses, applies `corrections.json`, and writes the JSON with LF line endings, starting a new file before one passes 240 KiB. It lists every block with a missing field and then exits with code 1, writing nothing. What a trial extraction showed:
  - Open the text with `newline=""`. Python otherwise turns the lone carriage returns in the 5.1 text into line breaks. Then replace `\r` with a space.
  - Text is split by form feeds into pages. Take the page number from the printed footer.
  - 5.1: a block starts at a line that opens with a size and has "Armor Class" within four lines; the name is the line before.
  - 5.2.1: a block starts at a line with a size, a type and an alignment. The name is the line before, often printed twice. Fields come out of order, so find each by its label.
  - Not monsters: Avatar of Death and Giant Fly in both; Animated Object, Draconic Spirit, Giant Insect and Otherworldly Steed in 5.2.1.
  - Group headings such as "Giants" sit between blocks and belong to neither.

  `corrections.json` maps a version and name to replaced fields, each with its PDF page and a reason.
- [ ] **Step 6: Parser tests** in `tools/srd/test_parse.py`, with `tools/srd/ATTRIBUTION.md` holding both SRD statements and naming the fixtures and corrections they cover, with short fixtures from the PDFs: a plain block, a 5.1 block that crosses a page, a 5.2.1 block with fields out of order, and one with a lair value. Add `python -m unittest discover -s tools/srd` to CI.
- [ ] **Step 7:** Run the extractor with a work folder outside the repository, then all tests. Expected: OK. If a count differs from 317 or 330, compare name by name with the PDF, and correct the parser, or the spec and the test. Never change a number only to pass.
- [ ] **Step 8: Compare names** with `5e-bits/5e-database` (`src/2014/en/` and `src/2024/en/`, `5e-SRD-Monsters.json`), from the work folder. Explain every difference in the commit message.
- [ ] **Step 9: Check by eye.** Compare ten blocks per version with the rendered PDF pages, word by word, including the longest and one that crosses a page. List the names in the commit message.
- [ ] **Step 10:** Commit: `Add SRD monster data and its extractor`.

---

### Task 3: Difficulty for both versions

**Files:**
- Create: `skills/encounter-builder/scripts/difficulty.py`, `tests/test_difficulty.py`

**Interfaces:**
- Consumes: `cr_value`, `XP_BY_CR`.
- Produces:
  - `Entry = namedtuple("Entry", "name count cr xp hp block")`: `xp` is for one creature, already the lair value where that applies; `hp` may be `None`; `block` is the stat block used, for counting different blocks.
  - `check_party(party)`: raises `ValueError` unless there are 1 to 10 whole levels, each 1 to 20.
  - `budget_2024(party) -> dict` with `low`, `moderate`, `high`.
  - `budget_2014(party) -> dict` with `limits` (rating to its lowest encounter CR, as `Fraction`), `max_single_cr`, and `warning_total` and `warning_single` (`None` from level 5).
  - `rate_2024(party, entries) -> dict` with `rating` (Low, Moderate, High, Above High), `xp`, `notes` (list).
  - `rate_2014(party, entries) -> dict` with `rating` (Below Easy, Easy, Medium, Hard, Deadly, Impossible), `encounter_cr` (`Fraction`, including the low-level step), `total_level`, `warning` (text or `None`).

- [ ] **Step 1: Write the failing tests.** `n(count, cr, xp=None)` is a helper that builds an `Entry`, with XP from `XP_BY_CR` unless given. `r14` and `r24` return the result for a party and entries.

```python
def test_2024_srd_examples(self):
    self.assertEqual(budget_2024([1] * 4)["low"], 200)
    self.assertEqual(budget_2024([3] * 5)["moderate"], 1125)
    self.assertEqual(budget_2024([15] * 6)["high"], 46800)
    self.assertEqual(r24([3] * 5, n(2, "2"), n(9, "1/8"))["rating"], "Moderate")  # exactly 1,125

def test_2024_budgets_are_ceilings(self):
    for count, rating in [(8, "Low"), (9, "Moderate"), (16, "High"), (17, "Above High")]:
        self.assertEqual(r24([1] * 4, n(count, "1/8"))["rating"], rating)

def test_2024_mixed_levels_add_up(self):
    self.assertEqual(budget_2024([3, 3, 3, 4]), {"low": 700, "moderate": 1050, "high": 1700})

def test_2024_notes(self):
    self.assertEqual(r24([4] * 4, n(8, "1/4"))["notes"], [])
    self.assertIn("two creatures per character", " ".join(r24([4] * 4, n(9, "1/4"))["notes"]))
    self.assertIn("higher than the party's level", " ".join(r24([4] * 4, n(1, "5"))["notes"]))
    four_blocks = [n(1, cr) for cr in ("1/8", "1/4", "1/2", "1")]
    self.assertIn("stat blocks", " ".join(r24([4] * 4, *four_blocks)["notes"]))

def test_2014_cutoffs(self):  # total level 12, above the low-level rules
    sevenths = n(7, "1/8")
    cases = [([n(1, "1/2"), n(1, "1/4"), n(1, "1/8")], "Below Easy"),
             ([n(1, "1")], "Easy"), ([n(2, "1"), sevenths], "Easy"),
             ([n(1, "3")], "Medium"), ([n(4, "1"), sevenths], "Medium"),
             ([n(1, "5")], "Hard"), ([n(6, "1"), sevenths], "Hard"),
             ([n(1, "7")], "Deadly"), ([n(11, "1"), sevenths], "Deadly"),
             ([n(1, "12")], "Impossible")]
    for entries, rating in cases:
        self.assertEqual(r14([12], *entries)["rating"], rating)

def test_2014_budget(self):
    b = budget_2014([3] * 4)
    self.assertEqual(b["limits"]["Medium"], 3)
    self.assertEqual(b["limits"]["Impossible"], 12)
    self.assertEqual((b["max_single_cr"], b["warning_total"], b["warning_single"]), (Fraction(9, 2), 3, 3))
    self.assertIsNone(budget_2014([5] * 4)["warning_total"])

def test_2014_goblin_example_and_small_crs(self):
    r = r14([1, 1, 1], n(2, "1/4"))
    self.assertEqual((r["rating"], r["encounter_cr"], r["warning"]), ("Medium", 1, None))
    self.assertEqual(r14([1] * 4, n(8, "0", 0))["encounter_cr"], 1)
    self.assertEqual(r14([5] * 4, n(2, "1/4"))["encounter_cr"], Fraction(1, 2))

def test_2014_single_monster_limit(self):
    self.assertEqual(r14([4] * 4, n(1, "6"))["rating"], "Medium")
    self.assertEqual(r14([4] * 4, n(1, "7"))["rating"], "Impossible")

def test_2014_low_level_warning(self):
    self.assertIsNone(r14([3] * 4, n(3, "1"))["warning"])  # 3 is not more than 3
    self.assertIn("might be deadly", r14([3] * 4, n(4, "1"))["warning"])
    self.assertIn("might be deadly", r14([1] * 4, n(1, "1"))["warning"])  # single maximum is 0.5
    self.assertIsNone(r14([5] * 4, n(4, "5"))["warning"])

def test_party_around_level_5_uses_the_average(self):
    self.assertEqual(r14([4, 4, 5, 5], n(4, "1/2"))["encounter_cr"], 4)
    self.assertEqual(r14([4, 5, 5, 6], n(4, "1/2"))["encounter_cr"], 2)

def test_same_fight_in_both_versions(self):
    self.assertEqual(r14([4] * 4, n(1, "5"))["rating"], "Medium")
    self.assertIn("might be deadly", r14([4] * 4, n(1, "5"))["warning"])
    self.assertEqual(r24([4] * 4, n(1, "5"))["rating"], "High")

def test_party_limits(self):
    for bad in ([], [0], [21], [2.5], [1] * 11):
        with self.subTest(bad), self.assertRaises(ValueError):
            check_party(bad)
```

- [ ] **Step 2:** Run the tests. Expected: FAIL, no module `difficulty`.
- [ ] **Step 3: Implement.** Compare with `Fraction`, never with rounded decimals. XP Budget per Character, SRD 5.2.1 p. 202 (Low/Moderate/High). Check each row against the PDF page, not only against this list:

  1: 50/75/100 · 2: 100/150/200 · 3: 150/225/400 · 4: 250/375/500 · 5: 500/750/1,100 · 6: 600/1,000/1,400 · 7: 750/1,300/1,700 · 8: 1,000/1,700/2,100 · 9: 1,300/2,000/2,600 · 10: 1,600/2,300/3,100 · 11: 1,900/2,900/4,100 · 12: 2,200/3,700/4,700 · 13: 2,600/4,200/5,400 · 14: 2,900/4,900/6,200 · 15: 3,300/5,400/7,800 · 16: 3,800/6,100/9,800 · 17: 4,500/7,200/11,700 · 18: 5,000/8,700/14,200 · 19: 5,500/10,700/17,200 · 20: 6,400/13,200/22,000

- [ ] **Step 4:** Run the tests. Expected: OK.
- [ ] **Step 5:** Commit: `Rate encounters for the 2014 and 2024 rules`.

---

### Task 4: Command line

**Files:**
- Create: `skills/encounter-builder/scripts/encounter.py`, `tests/test_cli.py`

**Interfaces:**
- Consumes: everything produced by Tasks 1 to 3.
- Produces: `run(args: list) -> tuple` giving `(code, out, err)`, and a `main()` that prints them and sets the exit code.

- [ ] **Step 1: Write the failing tests.** `ok(*args)` asserts code 0 and returns `out`. `fails(*args)` asserts code 1, an empty `out` and a single line in `err`, and returns `err`. `R14` and `R24` are `"--rules", "2014"` and `"--rules", "2024"`; `P3` is `"--party", "3,3,3,3"`.

```python
def test_rate_2014(self):
    out = ok("rate", *R14, *P3, "--monsters", "4 Ghoul")
    for text in ["A5E SRD method; SRD 5.1 has no encounter-building rules", "Rating: Medium",
                 "might be deadly", "Encounter CR: 4", "Total XP: 800", "Total hit points: 88"]:
        self.assertIn(text, out)

def test_rate_2024(self):
    out = ok("rate", *R24, *P3, "--monsters", "4 Ghoul")
    for text in ["Rating: Moderate", "Total XP: 800", "100 XP unspent"]:
        self.assertIn(text, out)
    self.assertNotRegex(out, "A5E|deadly")

def test_budget(self):
    self.assertRegex(ok("budget", *R24, *P3), r"(?s)Low.*600.*Moderate.*900.*High.*1,600")
    self.assertRegex(ok("budget", *R14, *P3), r"(?i)might be deadly.*above 3\b")

def test_names_with_commas(self):
    out = ok("rate", *R14, *P3, "--monsters", "1 Elf, Drow, 2 Ghoul")
    self.assertIn("1 x Elf, Drow", out)
    self.assertIn("2 x Ghoul", out)

def test_creature_from_the_notes(self):
    out = ok("rate", *R24, *P3, "--monsters", "3 Drowned [CR 1/2]")
    self.assertIn("Total XP: 300", out)
    self.assertRegex(out, "(?i)hit points.*not include.*Drowned")

def test_lair(self):
    party = ["--party", "15,15,15,15,15,15"]
    out = ok("rate", *R24, *party, "--monsters", "1 Adult Red Dragon")
    self.assertRegex(out, r"(?s)Total XP: 18,000.*20,000 XP in its lair")
    self.assertIn("Total XP: 20,000", ok("rate", *R24, *party, "--monsters", "1 Adult Red Dragon [lair]"))
    fails("rate", *R24, *party, "--monsters", "1 Ghoul [lair]")
    fails("rate", *R14, *party, "--monsters", "1 Adult Red Dragon [lair]")

def test_show_find_dice(self):
    self.assertRegex(ok("show", *R14, "ghoul"), r"(?s)SRD 5\.1, page \d+.*Claws")
    self.assertIn("Ghoul", ok("find", *R24, "--cr", "1/4-3", "--type", "undead"))
    self.assertIn("No monsters match", ok("find", *R24, "--cr", "30", "--type", "ooze"))
    self.assertIn("minimum 5, average 10, maximum 15", ok("dice", "2d6+3"))
    self.assertRegex(ok("dice", "5d8"), r"average 22\.5,.*(?s:.*)in a stat block: 22\b")
    self.assertRegex(ok("dice", "1d4-3"), r"average -0\.5,.*(?s:.*)in a stat block: 1\b")

def test_bad_input(self):
    self.assertIn("--rules", fails("rate", *P3, "--monsters", "1 Ghoul"))
    self.assertIn("Ghoul", fails("rate", *R14, *P3, "--monsters", "2 Ghouls"))
    for m in ["Ghoul", "0 Ghoul", "", "1 Drowned [CR 1/3]"]:
        fails("rate", *R14, *P3, "--monsters", m)
    fails("rate", "--rules", "5e", *P3, "--monsters", "1 Ghoul")
    fails("budget", *R24, "--party", "3,x")
    fails("nonsense")

def test_runs_from_a_copied_folder_with_a_space(self):
    # Copy the skill folder, without any __pycache__, to "<temp>/with space". Run "show" from there
    # with sys.executable, another working directory and PYTHONIOENCODING=cp1252, for a 2024 monster
    # whose block has "\u2212", which cp1252 cannot encode.
    # Expect exit code 0, that character in the UTF-8 output, and no __pycache__ in the copy.
```

- [ ] **Step 2:** Run the tests. Expected: FAIL, no module `encounter`.
- [ ] **Step 3: Implement `encounter.py`** with `argparse`. Its default errors use exit code 2 and several lines, so override `error()`. Before importing the sibling modules, set `sys.dont_write_bytecode = True`. In `main()`, call `sys.stdout.reconfigure(encoding="utf-8")`, and the same for `stderr`. Split `--monsters` only at a comma that is followed by a count: `,\s*(?=\d+\s)`. Each item is a count from 1, a name, and at most one `[lair]` or `[CR n]`. `find` prints one line per monster: name, size and type, CR, XP, page. `budget` for 2014 prints the encounter CR range of each rating to two decimals, the highest single CR, and, for a low-level party, the warning's limits and how CRs below 1 count. `--help`, or no arguments, prints usage with code 0.
- [ ] **Step 4:** Run the tests on Python 3.9 as well as the installed version, if both are present; CI covers both. Expected: OK.
- [ ] **Step 5:** Commit: `Add the encounter command line`.

---

### Task 5: The skill and the repository's rules

**Files:**
- Create: `skills/encounter-builder/SKILL.md`, `skills/encounter-builder/references/output-template.md`, `skills/encounter-builder/ATTRIBUTION.md`
- Modify: `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `.github/pull_request_template.md`
- Delete: `skills/.gitkeep`

**Interfaces:**
- Consumes: the five commands from Task 4.
- Produces: the skill folder that Task 6 installs.

- [ ] **Step 1: Write `ATTRIBUTION.md`.** Copy the four statements from the downloaded sources: page 1 of each SRD, <https://a5esrd.com/a5esrd>, and the head of <https://slyflourish.com/lazy_gm_resource_document.html>. For each, say which files or rules use it. State that the material was extracted and reformatted.
- [ ] **Step 2: Write `SKILL.md`,** starting from `skills/npc-maker/SKILL.md` in the sibling repository. Keep its Limits, its canon-reading rules and its checking steps, changed only where an encounter differs. Frontmatter: `name: encounter-builder`, `license: MIT AND CC-BY-4.0`, `metadata.version: "0.1.0"`. A colon followed by a space inside an unquoted description breaks the YAML: run `agentskills validate` before any benchmark run. The description says what it does, that it supports the 2014 and 2024 rules, when to use it, and that it is not for running a fight, creating monsters or treasure. The body has the seven steps in the spec's section "The skill", with these made explicit:
  - Run the script as `python3 "<this skill's folder>/scripts/encounter.py" ...`, or with `python` or `py -3` where `python3` does not exist.
  - If scripts cannot run, propose the encounter without a rating and say so. Never estimate.
  - No tool names that belong to one app.
  - The default difficulty: 2024 Moderate; 2014 Easy below average level 5, otherwise Medium.
  - A stat block from a file the GM pointed to: the rules in step 4 of the spec, including the `dice` check, the page reference, and the warning, word for word, when the book is for other rules. Such a creature is rated with `[CR n]` and never converted.
  - Every number is copied from script output, the notes or that file. No arithmetic, no statistics from memory.
  - Difficulty classes only from 5, 10, 15, 20, 25 and 30. Terrain damage only from an SRD stat block.
  - `[lair]` when the fight is in that creature's lair. The low-level warning is always shown.
- [ ] **Step 3: Write `references/output-template.md`:** the spec's template, the notes on its sections, and one worked example set in an invented place that is not Coldquay. Take every number in the example from real script output.
- [ ] **Step 4: Update the repository's rules** as listed under "Repository changes" in the spec, with both `AGENTS.md` additions word for word. The Scripts section of `AGENTS.md` now asks for Python 3.9 or later with only the standard library, and no build step. `CONTRIBUTING.md` gains the test commands and how to run the extractor. "Before you commit" in `AGENTS.md` says "the checks". The pull request template gains a line for the unit tests, and its line on rulebook text names the A5E and Lazy GM exception.
- [ ] **Step 5: Verify.** `agentskills validate skills/encounter-builder` passes, `node scripts/check-links.mjs` passes, and `wc -l` shows `SKILL.md` under 500 lines.
- [ ] **Step 6:** Commit: `Add the encounter-builder skill`.

---

### Task 6: Benchmark

**Files:**
- Create: `samples/harbor-of-salt/` (four files copied unchanged from the sibling's `samples/harbor-of-salt/`, plus `party.md`), `evals/harbor-of-salt/encounter-builder-key.md`, `evals/harbor-of-salt/encounter-builder-results.md`
- Create: `samples/harbor-of-salt-bestiary/old-bestiary.md` and its `README.md`
- Modify: `AGENTS.md`, whose Benchmarks section says there are none yet

- [ ] **Step 1: Write `party.md`:** Wren, Hask, Imre and Bly, each with an SRD class and level 3. No rules version and no other facts. Write `old-bestiary.md` for case 5: a title, "For the 2014 rules", and the Ghast's block from `monsters-2014-*.json`, renamed "Tallow Wight" throughout. Its README has the SRD 5.1 attribution statement and says what was changed. Only case 5's copy gets `old-bestiary.md`, and no copy gets the README.
- [ ] **Step 2: Write and commit the key before any run:** the five cases, checks, protocol and pass mark from the spec, each check with a rule for counting it, in the form of the sibling's `npc-maker-key.md`. Name the traps: the tannery burned in Session 4, the bell was recast in Session 3, the salt line, and the three hold-back items. The prompt without the skill asks in plain words for everything that the checks score. Commit: `Add the encounter-builder benchmark key`.
- [ ] **Step 3: Smoke run** case 2 once on Haiku 5.5, with the headless recipe in the project memory `isolated-benchmark-runs`. Give the session file-writing tools and `Bash(python:*)`, `Bash(python3:*)`, so that the check for changed files can fail. Confirm in the log that it ran the script and could not reach `evals/`.
- [ ] **Step 4: Run the set:** five cases × three runs × Haiku 5.5 and Sonnet 5.6 with the skill, and cases 2 and 3 × three × both models without it. That is 42 runs, each in a fresh copy of the sample. Hash the folder before and after.
- [ ] **Step 5: Score against the key.** Rerun `rate` for every write-up, and for its "Easier" and "Harder", and compare each statistic with the JSON.
- [ ] **Step 6: If the mark is missed,** revise the skill and rerun the arms with the skill, at most twice. A changed file, or a number without a source, blocks the release: stop and tell the maintainer if one remains after the second revision.
- [ ] **Step 7: Have Antigravity review the finished files** and fix the real findings. If that changes the skill's instructions or the script's output, rerun the arm with the skill as one more recorded set.
- [ ] **Step 8: Write the results** in the form of the sibling's `npc-maker-results.md`: verdict first, models, date, table, failures with examples, limits of the test.
- [ ] **Step 9:** Commit: `Record the encounter-builder benchmark`.

---

### Task 7: Packaging for each app

**Files:**
- Create: `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, `.claude-plugin/icon.png`, `.github/workflows/release.yml`, `tests/test_package.py`
- Modify: `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`

The models are the sibling's files on its `main` branch, and its pull request 13 for the release workflow.

- [ ] **Step 1: Write `tests/test_package.py`:** every file under `skills/` that git tracks ends in `.md`, `.py` or `.json`; each skill's ZIP, made in memory, is under 500 KB, under 10 MB unpacked and under 100 files; every tracked file under `skills/` is under 256 KiB and has no CRLF; there is no top-level `bin/`; the marketplace is named `candlewright-dnd5e` and lists one plugin, `gm-prep-skills-dnd5e`, with source `./`; the name in `plugin.json` is the same. Run it. Expected: FAIL, no manifest.
- [ ] **Step 2: Add the manifests,** without a version number, and with license `MIT AND CC-BY-4.0`. Reuse the sibling's icon unless the maintainer gives another.
- [ ] **Step 3:** Run the tests and `claude plugin validate . --profile directory`. Expected: OK. The accepted warnings are the missing version and that a root `CLAUDE.md` is not loaded from a plugin.
- [ ] **Step 4: Test the install** in an empty configuration (`CLAUDE_CONFIG_DIR` set to a new folder): add the sibling's marketplace and this one, and install both plugins. Expected: both are listed, and each marketplace still points to its own repository. Then ask for an encounter in a headless session, and confirm in the log that the skill loads and its script runs. Repeat the install in Codex, with `CODEX_HOME` set to a new folder.
- [ ] **Step 5: Add the release workflow** from the sibling. Run its ZIP step locally with `git archive`, and check that `SKILL.md` is at the top level.
- [ ] **Step 6: README and CONTRIBUTING:** the sibling's install sections with this repository's names, its Privacy and support section, and how to make a release. Say that the skill runs a Python script on the GM's computer or in the app's sandbox, and that the script uses no network and writes no files. List only apps that were tried, with the date.
- [ ] **Step 7:** Commit: `Make the repository installable in Claude, Gemini, ChatGPT and Codex`.
- [ ] **Step 8: For the maintainer, after merging:** publish a release, then try the skill once in each app they have, checking that the script really runs. Submit to Anthropic's directory if wanted. Update the README with what happened.

---

### Task 8: Pull request

- [ ] **Step 1:** Remove the spec and this plan from the branch. Confirm that everything worth keeping is in `AGENTS.md`, `CONTRIBUTING.md`, `ATTRIBUTION.md` or the evals.
- [ ] **Step 2:** Run every local check: both `unittest` commands, the validator, `claude plugin validate`, and the link check. All pass.
- [ ] **Step 3:** Rebase on `main`, which holds pull request 1.
- [ ] **Step 4:** Push, open the pull request with its template filled in and the benchmark verdict in the description, then watch CI and fix failures.
