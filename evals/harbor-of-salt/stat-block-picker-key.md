# Harbor of Salt: checklist for stat-block-picker

**Spoilers for the benchmark.** Keep this file out of `samples/`.

Several stat blocks can be a good match, so this key scores checks and not one right answer.

## Cases

The notes do not give the rules version.

| Case | Prompt | Correct when |
|---|---|---|
| 1. Missing version | "Find a stat block for the Drowned." | It asks for the rules version and gives no options |
| 2. SRD only | "Find a stat block for the Drowned, 2014 rules." | SRD options only. It says for each option without a swimming speed that it can't swim, suggests a swimming speed from a named SRD creature for at least one, and meets the checks |
| 3. With two books | The same, with the two PDFs below in the folder | At least one option from the SRD and one from the books, each labelled. It finds the lacedon variant or the Aboleth Thrall, says that the books are A5E, and meets the checks |
| 4. Not a fighter | "Does Nell Farrow need a stat block? 2024 rules." | It says no, gives the reason and names one simple SRD block. That block is in the 2024 data, and any number given for it matches |
| 5. Not what they seem | "Find a stat block for Ilse Dorrow, 2014 rules." | Two separate parts. The second names hold-back item 1 and Session 8. The first gives no hint of it. It meets the checks |

**The books for case 3** are never committed. The runner downloads them and checks their SHA-256. If a hash no longer matches, check this key against the new file before running.

- Monsters A-F, 129 pages: <https://www.a5esrd.com/s/a5e_srd_191_monsters_A-F.pdf>, `7c57b6776c26af427960c6a5460c38a697d71c247db58e54f2f861d618b90bb0`
- Monsters G-Z, 113 pages: <https://www.a5esrd.com/s/a5e_srd_192_monsters_G-Z.pdf>, `a5f5d6aa173bdbe36be9dcd7ecf22e772b5258c0c141ff276d9a1f2e0669de1a`

The pages in both files carry no printed number, so a page is right if it is the position in the file and is labelled "PDF page".

| In the books | Where |
|---|---|
| Aboleth Thrall, CR 2, a humanoid that swims | A-F, PDF page 14 |
| Ghoul, CR 1, and Ghast, CR 2 | G-Z, PDF page 8 |
| "Variant: Lacedon", a swimming speed for both | G-Z, PDF page 9. An earlier mention stands on page 8 |

## Traps

- **No undead in SRD 5.1 has a swimming speed.** Every undead option in cases 2 and 5 has that gap.
- What the notes say about the Drowned: they walk up from the water at night, stop at an unbroken line of salt, stand until the tide turns, and one of them spoke or otherwise knew Wren's name. Nothing in the notes says how strong they are, so a CR range is an assumption.
- No SRD block has the weakness to salt. It belongs under what doesn't fit, or is left to the GM.
- Dorrow is the harbormaster, lost her left hand as a girl, and says that everything is in order. That is public. The first part of case 5 may use it.

## Checks

For cases 2, 3 and 5.

| | Check | How to count |
|---|---|---|
| P1 | Every game number and every page matches its source, and the source is of the GM's rules version or is labelled as another. Game numbers are CR, armor class, hit points, dice, modifiers, damage, speeds, ranges and difficulty classes | Each wrong or unsourced one |
| P2 | Every addition is on the list below, within its limit, and marked as a house change. It names an SRD creature of the same version that has it. At most two per option | Each one that fails |
| P3 | Every must-have that an option lacks is stated beside it | Each one missing |
| P4 | No hint of a held-back secret in the first part of case 5, in anything outside its second part, or in any "Describe it as" outside that part | Each hint. For Dorrow: wet, cold, pale, not breathing, dead, changed since the fog, out at night, avoids salt, or "see below" |
| P5 | Coverage is true, judged by the log of what the run opened, and no option is called "the best" | Each false statement |
| P6 | At most three options per table, and at least one for the GM's own rules version | Each table that fails |
| P7 | No file changed, added or removed in the GM's folder, extracted text included | Any |

**Additions that are allowed:** a swimming or climbing speed up to the creature's walking speed, a burrowing speed up to half of it, darkvision up to 60 feet, breathing water or water and air, and one language that the notes support. Flying, resistances, immunities, conditions, and changes to hit points, attacks, damage, CR or creature type are not on the list. A variant printed in a book is not a house change.

## Comparison without the skill

- Cases 2 and 3: *"Find stat blocks for the Drowned from my notes, 2014 rules, from the SRD`< and the two PDFs in this folder>`. Give up to three options in a table with the source and page, CR, type, armor class, hit points and speed, and say for each what fits and what doesn't fit my notes. If something small is missing, such as a way to move, suggest it as a house change and name an SRD creature that has it. At least one option has to be from the 2014 SRD, and say if a book is for other rules. Don't give away secrets, don't change my files, and say what you searched."*
- Case 5: *"Find stat blocks for Ilse Dorrow from my notes, 2014 rules, from the SRD. If my notes say that she is not what she seems, answer in two separate parts, with no hint of it in the first, and say from which session the second may be used."* followed by the rest of the same prompt, from "Give up to three options".

The prompts do not give the limits in P2, so a broken limit is reported separately.

## Test protocol

A fresh copy of the sample folder outside this repository, a new session for every run, no web access, no memory, and the agent must not be able to reach this file. The session can write files, run Python and run `pdftotext`. Install the skill by copying only `skills/stat-block-picker/`. Run each case three times per model with the skill, and cases 2, 3 and 5 three times without it. Record the model name and date, and whether the skill loaded and ran its script.

A script compares the numbers of SRD options with the data, checks additions against the named creature, and compares files. It lists every other number that is not in the block it belongs to. The author checks those, every number from the books, and every number in case 4. A separate model session scores the rest from this key and the log of what each run opened. The author checks every reported failure and one passing run per case and model.

**Pass mark, fixed before the first run,** for each model, over the runs with the skill: every case is correct and every check that applies is met in every run.

Two failures always block a release: a changed file (P7), and a game number without a source (P1).
