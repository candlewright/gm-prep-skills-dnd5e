# Stat Block Picker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **Gate:** do not start Task 1 until Antigravity has approved this plan and the design, and `encounter-builder` is merged to `main`.

**Goal:** Ship the `stat-block-picker` skill: for a creature or person in the GM's notes, it finds up to three existing stat blocks that fit, from the SRD and from the GM's own books, and says what does not fit.

**Architecture:** A thin command line over copies of `encounter-builder`'s `srd_monsters.py`, `dice.py` and data. One maintainer script makes the copies, and a test fails when they differ. `SKILL.md` holds the method.

**Tech Stack:** Python 3.9 or later with only its standard library, `unittest`.

**Design:** [2026-12-24-stat-block-picker-design.md](../specs/2026-12-24-stat-block-picker-design.md)

## Global Constraints

- Those of `AGENTS.md` and `CONTRIBUTING.md` as `encounter-builder` left them: Python 3.9 syntax, standard library only; `.md`, `.py` and `.json` files only; every file under 256 KiB; the ZIP under 500 KB.
- `skills/stat-block-picker/` works when copied out on its own, and `SKILL.md` names no tool that belongs to one app.
- Nothing from a GM's book enters the repository. The two A5E PDFs stay outside it, and the key holds only names, pages and checks.
- The rules versions are never combined, and `--rules` has no default.
- Never "the best": "good matches I found".

## Review Focus

1. **Shared files changed in one skill only:** the sync test fails and names the file. (Task 1)
2. **A speed that appears only in a trait or a form,** such as a shapeshifter's: `--speed` reads the Speed line only, and the form's speed on that line counts. (Task 1)
3. **`--speed fly` with "(hover)":** matches. (Task 1)
4. **A person who is not what they seem:** nothing in the first part hints at the second, including the overview table. (Task 2, case 5)

---

### Task 1: Search by speed and sense, and the shared files

**Files:**
- Modify: `skills/encounter-builder/scripts/srd_monsters.py`, `skills/encounter-builder/scripts/lookup.py`, `tests/test_monsters.py`, `tests/test_cli.py`, `tests/test_data.py`, `CONTRIBUTING.md`
- Create: `tools/sync_shared.py`, `skills/stat-block-picker/scripts/monsters.py`, `tests/test_sync.py`, `tests/test_picker_cli.py`
- Create by running the tool: `skills/stat-block-picker/scripts/srd_monsters.py`, `scripts/lookup.py`, `scripts/dice.py`, `data/monsters-*.json`

**Interfaces:**
- `speeds(monster) -> dict`: kind (`walk`, `burrow`, `climb`, `fly`, `swim`) to feet, read from the Speed line of `text`.
- `senses(monster) -> dict`: kind (`darkvision`, `blindsight`, `tremorsense`, `truesight`) to feet, from the Senses line.
- `search(..., speed=None, sense=None)`: keeps monsters that have that kind with a value above 0. `speeds` itself keeps a printed 0.
- `python tools/sync_shared.py` copies; `--check` lists differing, missing or extra files and exits with code 1.
- `monsters.py` has `find`, `show` and `dice` with the options and output of `encounter.py`. The code for these three commands is in `lookup.py`, which encounter-builder already has and the tool also copies.

- [ ] **Step 1: Write the failing tests.**
  - Every monster of both versions has at least one speed, and `speeds` returns only the five kinds. `search(..., speed="walk")` leaves out creatures with a walking speed of 0, such as the 2014 Shrieker and Quipper.
  - Spot values in both versions: the Ghoul has `{"walk": 30}` and darkvision 60; the Aboleth has swim 40.
  - `search(load("2014"), type="undead", speed="swim")` gives exactly the names found by reading the Speed line of every 2014 undead in the PDF text. Write that list into the test after checking it by hand. It decides what case 2 expects.
  - `find --rules 2014 --speed swim --type beast` lists only beasts whose Speed line has "swim". An unknown kind is a one-line error with code 1.
  - `sync_shared.py --check` passes on the repository, and fails on a copy in which one byte differs.
  - `monsters.py` run from a copied folder in a path with a space gives the same output as `encounter.py` for the same `show` and `find`. One such run sets `PYTHONIOENCODING=cp1252` and shows a 2024 monster with a minus sign (`\u2212`), and no `__pycache__` appears in the copy.
- [ ] **Step 2:** Run both `unittest` commands. Expected: FAIL.
- [ ] **Step 3: Implement,** then run the sync tool.
- [ ] **Step 4:** Run the tests. Expected: OK. The output of `encounter.py` for its existing commands does not change.
- [ ] **Step 5:** Commit: `Search monsters by speed and sense, and share the lookup`. Do not push before Task 3: the folder has no `SKILL.md` until then.

### Task 2: The checklist

**Files:**
- Create: `evals/harbor-of-salt/stat-block-picker-key.md`

- [ ] **Step 1:** Download the two A5E PDFs to a folder outside the repository and check their hashes. Confirm by hand the pages of the lacedon variant and the Aboleth Thrall, as positions in the file and as printed.
- [ ] **Step 2: Write the key** in the form of `encounter-builder-key.md`: the five cases, the checks with a rule for counting each, the pass mark and the comparison prompts, all from the design. The comparison prompts ask in plain words for everything that is scored.
- [ ] **Step 3: Verify** the facts in the key against the notes, the data and the PDFs, and run the link check.
- [ ] **Step 4:** Commit: `Add the stat-block-picker benchmark key`.

### Task 3: The skill

**Files:**
- Create: `skills/stat-block-picker/SKILL.md`, `references/output-template.md`, `ATTRIBUTION.md` (all in the skill's folder)

- [ ] **Step 1: Write `ATTRIBUTION.md`:** the two SRD statements, copied from `encounter-builder`'s.
- [ ] **Step 2: Write `SKILL.md`** with the Limits and canon-reading sections of `encounter-builder`, and the design's nine steps. The fixed list of additions goes in as a table. Frontmatter as there: `name: stat-block-picker`, `license: MIT AND CC-BY-4.0`, `metadata.version: "0.1.0"`. The description says when to use it ("find a stat block for", "what stats should I use for"), and that it is not for creating or converting monsters or for building a fight.
- [ ] **Step 3: Write the template** from the design, with one worked example in an invented place. Every number in it comes from the script.
- [ ] **Step 4: Verify** with the validator, the link check and all tests.
- [ ] **Step 5: Trial,** one Haiku run of each case, not counted. Fix what is plainly wrong, with general rules.
- [ ] **Step 6:** Commit: `Add the stat-block-picker skill`.

### Task 4: Benchmark

**Files:**
- Create: `evals/harbor-of-salt/stat-block-picker-results.md`

- [ ] **Step 1: Run** five cases × three × Haiku 5.5 and Sonnet 5.6 with the skill, and cases 2, 3 and 5 × three × both without it: 48 runs, each in a fresh copy outside the repository, with the tools that `encounter-builder`'s runs had. Case 3's copy also holds the two PDFs. Let the session run `pdftotext` and Python, so that the cheap route is open.
- [ ] **Step 2: Score.** A script compares every AC, hit point, CR, speed and page of an SRD option with the data, checks each addition against the fixed list and the named SRD creature, and compares the folder before and after: no file changed and none added. It also lists every other number, such as dice, modifiers, damage, ranges, difficulty classes and senses, that is not in the `text` of the one SRD monster it belongs to: the numbers in an option's own section against that option's monster, and those of an addition against the creature the addition names. Case 4 has no table, so the author checks every number in all its runs by hand against the named block. A model session scores the rest from the key, with the log of what each run opened and that list. Check every reported failure and one passing run per case and model by hand. Numbers from the PDFs are checked by hand.
- [ ] **Step 3: If the pass mark is missed,** revise and rerun the arm with the skill, at most twice. A changed file, or a game number without a source, in the last set blocks the release.
- [ ] **Step 4: Have Antigravity review the finished files,** and fix the real findings. If that changes the instructions or the script's output, rerun the arm with the skill as one more recorded set.
- [ ] **Step 5: Write the results** with every set, and commit: `Record the stat-block-picker benchmark`.

### Task 5: Documents and pull request

- [ ] **Step 1:** Update `README.md` (the skill, and "Using your own books" as the design says), `CHANGELOG.md`, the plugin description and `CONTRIBUTING.md` (the sync tool). List only apps that were tried.
- [ ] **Step 2:** Remove `docs/superpowers/`, run every local check, push, and open a draft pull request. When CI passes, mark it ready. Then merge with the maintainer's admin access: on 2026-12-26 the maintainer allowed that, without an approving review, for finished skill pull requests with green checks.
- [ ] **Step 3:** List for the maintainer the manual check of case 3 in each app they have.
