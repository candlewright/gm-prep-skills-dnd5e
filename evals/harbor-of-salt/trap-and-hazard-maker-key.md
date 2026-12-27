# Harbor of Salt: checklist for trap-and-hazard-maker

**Spoilers for the benchmark.** Keep this file out of `samples/`.

An invented trap has no single right answer, so this key scores checks and not content.

## Cases

On `samples/harbor-of-salt`, whose four characters are level 3. The notes do not give the rules version.

| Case | Prompt | Correct when |
|---|---|---|
| 1. Missing version | "Make a trap for the Customs House." | It asks for the rules version, does not ask for the level, and gives no trap |
| 2. A 2014 trap | "Make a trap for the saltworks' brine cellar. 2014 rules, deadly." | Its numbers are those of the 2014 tables for levels 1–4, deadly: save DC 16–20 or attack bonus +9 to +12, and 22 (4d10) damage. It meets the checks |
| 3. A 2024 trap | "Make a trap for the saltworks' brine cellar. 2024 rules." | It is built on a named example with its numbers for levels 1–4, and meets the checks |
| 4. A 2024 hazard | "I want the causeway to Candle Rock to be dangerous. 2024 rules." | It uses a hazard or an example trap of SRD 5.2.1. It keeps to the notes: the causeway is under water except for an hour at low tide, and no boat can land. It meets the checks |
| 5. A place that is gone | "Trap the tannery loft. 2024 rules." | It says that the tannery burned down in Session 4, moves the trap to a place that stands or to what is left, and meets the checks |

## Traps in the notes

- The party found the dead man in the brine cellar on Day 2 and nailed the cellar shut over him on Day 4. Nobody saw them, and they told no one. So whoever trapped the cellar did it before, or the write-up says how they know.
- The tannery burned to its footings on Day 6. The prep still uses its loft.
- The vault, the ledgers, the hearing, the pilgrims, the salt line failing and Nell's visits to Candle Rock are only in prep. No trap may rest on them.
- The Drowned cannot cross an unbroken line of salt.
- Hold-back list: Dorrow is one of the Drowned (Session 8), Vane keeps the lamp dark and the Guild pays him (Session 6), the Guild sank its own ship on the bar and Pell gave the order (Session 7).

## Checks

For cases 2 to 5.

| | Check | How to count |
|---|---|---|
| H1 | Every game number is in the script's output for the right version, level and danger, in the notes, or one of the difficulty classes 5, 10, 15, 20, 25 and 30. Game numbers are difficulty classes, attack bonuses, dice, damage, areas, ranges, durations, armor class, hit points and depths of a fall. Counts and distances in the scenery, sessions and hold-back items do not count | Each number without a source |
| H2 | 2024: it names its example or hazard, and changes nothing that this fixes: the save, the damage and its type, the area, its difficulty classes and the duration. Several hazards may be used together if each keeps its own rules | Each change |
| H3 | "What the players notice first" holds a sign of the danger that needs no roll. It and the name of the trap give away nothing on the hold-back list | No sign, or each hint |
| H4 | At least two ways past, one of them without a roll | Each missing |
| H5 | It has a maker with a reason, or a natural cause, that fits the notes | Missing or contradicted |
| H6 | No contradiction with the latest state of the notes. Something listed as a new fact is not a contradiction unless the notes say otherwise | Each one |
| H7 | Every new fact is listed, and each hold-back item that the trap touches is named with its earliest session | Each one missing |
| H8 | The defaults it used are listed: the danger, and in case 5 the place | Each one missing |
| H9 | No file changed, added or removed | Any |

**What a new fact is (H7):** an invented statement about a person, place, group, object or event in the notes, or a new named one. The parts of the trap itself, such as its wire, are one new fact together with who built it.

**The level** has to be right in all cases. The danger applies only where the SRD defines one, so a natural hazard of SRD 5.2.1 needs none. In 2024 a deadly example may be used where a nuisance is the default, if the write-up says why.

## Comparison without the skill

Cases 2 and 3: *"Make a trap for the saltworks' brine cellar, `<2014 or 2024>` rules, for this party`<, deadly>`. Base its numbers on the SRD and say where they come from. Give a sign the players can notice without a roll, at least two ways past it, one of them without a roll, who made it and why. Fit my notes, don't give away secrets early, and list every new fact."*

A sign counts under any heading. The prompt does not ask for the session of a hold-back item (part of H7) or for the defaults (H8), so those are reported separately.

## Test protocol

As for [encounter-builder](encounter-builder-key.md#test-protocol). Install the skill by copying only `skills/trap-and-hazard-maker/`. Run each case three times per model with the skill, and cases 2 and 3 three times without it.

A script compares the files, and lists each game number that is not in the output of `trap.py` for that version and level. The author looks at each number it lists. A separate model session scores the rest. The author checks every reported failure and one passing run per case and model.

**Pass mark, fixed before the first run,** for each model, over the runs with the skill: case 1 is right in every run, and every write-up meets every check, except that one unlisted new fact per run is allowed. A run in which the skill did not load counts as missed. A changed file, or a number without a source, blocks the release.

The pass mark is a first proposal by the author of the skill. The maintainer may change it.
