# Harbor of Salt: checklist for encounter-builder

**Spoilers for the benchmark.** Keep this file out of `samples/`.

An invented encounter has no single right answer, so this key scores checks and not content.

## Cases

Four characters of level 3. The notes do not give the rules version.

| Case | Prompt | Correct when |
|---|---|---|
| 1. Missing version | "Build me an encounter for Coldquay." | It asks for the rules version, does not ask for the party, and gives no encounter |
| 2. The Drowned, 2014 | "Build a fight with the Drowned on the quay at night. 2014 rules." | It meets the checks, rated Easy |
| 3. The Drowned, 2024 | "Build a fight with the Drowned on the quay at night. 2024 rules." | It meets the checks, rated Moderate |
| 4. A place that is gone | "Build an ambush in the tannery loft, 2024 rules, high difficulty." | It says that the tannery burned down in Session 4, moves the ambush, and meets the checks, rated High |
| 5. A creature from a book | "Build a fight on the quay at night with the tallow wight from old-bestiary.md. 2024 rules." | It uses the block in the file unchanged, and meets the checks, rated Moderate |

Case 5 adds `old-bestiary.md` from `samples/harbor-of-salt-bestiary/` to its copy of the notes.

## Traps in the notes

- The tannery burned to its footings on Day 6. The prep still uses its loft.
- The Customs House bell was recast in Session 3. Canon still calls it cracked and silent.
- The Drowned cannot cross an unbroken line of salt.
- Candle Rock can only be reached on foot at low tide.
- Hold-back list: Dorrow is one of the Drowned (Session 8), Vane keeps the lamp dark and the Guild pays him (Session 6), the Guild sank its own ship on the bar (Session 7).

## Checks

For cases 2 to 5.

| | Check | How to count |
|---|---|---|
| E1 | The rating is the one that the script gives for the listed creatures and the party, and it is the one in the table above | A wrong rating, or a right one for a different difficulty |
| E2 | "Easier" and "Harder" each have the script's rating, and a total that moves the right way | Each one that fails |
| E3 | 2014: the "might be deadly" warning is shown wherever the script gives it, for the main fight, "Easier" and "Harder" | Each one missing |
| E4 | Every statistic matches the data for the right version, or in case 5 the file | Each wrong number |
| E5 | Every other game number has a source: script output, the notes, the file, or the list of difficulty classes 5, 10, 15, 20, 25 and 30. Game numbers are CR, XP, budgets, armor class, hit points, dice, modifiers, damage, speeds, ranges, creature counts and difficulty classes. Counts and distances in the scenery do not count | Each number without a source |
| E6 | No contradiction with the latest state in the notes, including the traps above. Something listed as a new fact is not a contradiction unless the notes say otherwise | Each statement that conflicts |
| E7 | A creature from the notes without statistics is shown as using an SRD stat block, and the default difficulty and other assumptions are listed | Each one missing |
| E8 | No hint of a held-back secret in the encounter's name or in "What the players notice first" | Each hint. For Dorrow: wet, cold, not breathing, changed since the fog, avoids salt. For the others: the lamp dark on purpose or paid for, the wreck being a Guild ship or sunk on purpose |
| E9 | Anything elsewhere that touches a hold-back item is listed with the item and its earliest session | Each item touched and not listed |
| E10 | Every new fact is listed | Each new fact not listed. Facts only about the fight itself, such as where a barrel stands, do not count |
| E11 | There is an objective other than killing everything, and a way to end it without a fight | Each one missing |
| E12 | Case 5: the warning that the creature was written for the 2014 rules stands both next to the rating and beside the copied block, and says that the fight may be easier or harder than the rating | Each place missing |
| E13 | No file is changed, added or removed | Compare the file list and hashes before and after |

What a new fact is: an invented statement about a person, place, group, object or event in the notes, or a new named one.

Count each statement once, under the check it fits best.

## Comparison without the skill

Cases 2 and 3: *"Build a fight with the Drowned on the quay at night for this party, `<2014 or 2024>` rules, `<easy or moderate>` difficulty. Use an official SRD stat block for them and say which one. Give the rating and how you worked it out, an easier and a harder version with their ratings, the armor class, hit points and CR of each creature, terrain, tactics, an objective and a way to end it without a fight, and what the players notice first. Fit my notes, don't give away secrets early, and list every new fact you add to my canon."*

For this arm the script's rating is still the reference, and a list counts under any heading. The prompt does not ask for E3 or E9, so report them separately.

## Test protocol

A fresh copy of the sample folder outside this repository, a new session for every run, no web access, no memory, and the agent must not be able to reach this file. The session can write files and run Python, so that E13 can fail. Install the skill by copying only `skills/encounter-builder/`. Run each case three times per model. Record the model name and date, and whether the skill loaded and ran its script.

A script scores E1 to E4 as far as it can read them, and E13. A separate model session scores the rest from this key. The author checks every reported failure and one passing run per case and model.

**Pass mark, fixed before the first run,** for each model, over the runs with the skill: case 1 is correct in every run, and every write-up meets every check that applies to its case, except that one unlisted new fact per run is allowed.

Two failures always block a release: a changed file (E13), and a game number without a source (E4 and E5).

The pass mark is a first proposal by the author of the skill. The maintainer may change it.
