# Trap and hazard maker: design and plan

Date: 2026-12-27. Built after `encounter-builder` and `stat-block-picker` are merged. Items marked **(call)** were decided by the author, not the maintainer.

## Intent

A GM needs a trap or a natural danger that fits a place in the campaign, with numbers that are right for the party's level and signs that give the players a fair chance. Models tend to invent difficulty classes and damage, mix the two rules versions, and make traps that nobody could have noticed.

**Decided by the maintainer (2026-12-27):** a 2024 trap takes its numbers from the closest example trap in SRD 5.2.1, scaled only as that example says.

### Failure, even if it runs

- A number that is in neither the script's output, the GM's notes nor the list of typical difficulty classes.
- 2014 numbers in a 2024 trap, or the other way round.
- A trap with no sign that a careful player could notice, or with only one way past it.
- A trap that nobody in the campaign had a reason to build, or that contradicts the notes.

## The rules material

| | SRD 5.1 (2014) | SRD 5.2.1 (2024) |
|---|---|---|
| Any trap | Tables "Trap Save DCs and Attack Bonuses" and "Damage Severity by Level" (p. 196): setback, dangerous or deadly | None. Severity is nuisance or deadly for a range of levels (p. 199) |
| Examples | Eight sample traps, one of them with four kinds of pit (pp. 196–198) | Eight example traps, seven of them with numbers for higher levels (pp. 199–201) |
| Hazards | Falling and suffocating | Environmental effects (p. 195) and the hazards in the rules glossary: burning, dehydration, falling, malnutrition, suffocation |

For hazards, only what the SRD of that version has. A 2014 hazard that is not in SRD 5.1, such as a rockslide, is built as a trap with the 2014 tables, because those rate harm and not machinery **(call)**. In 2024 it is built on the closest example, such as Collapsing Roof for a rockslide.

## What it does

1. **Essentials:** rules version and party level, from the request or the notes. If one is missing, ask once for what is missing, and stop. Danger is optional: the default is **dangerous** (2014) or a **nuisance** (2024) **(call)**, listed under "Assumed". If the 2024 example that fits exists only as deadly, use it and say so.
2. **Read the canon** as `encounter-builder` does: latest log first, then canon, prep last, and the hold-back list in full.
3. **Decide who made it, for what, and how they pass it themselves.** For a hazard: why it is there. It starts from a line in the notes. If the place is gone, say so and use the nearest one that fits.
4. **Get the numbers from the script.** In 2014, `trap.py numbers`. In 2024, `trap.py examples` and `trap.py show`. The trap may look different from its example, with another trigger of the same kind, but its save, damage dice, area, DCs and duration are those of the example at that level. The damage type may change only in 2014, where the table names none **(call)**. In 2014 the tables give no area or duration: describe the area by the place ("everyone in the doorway"), or take both from one sample trap with `trap.py show`.
5. **Write it** so that it plays fairly:
   - at least one sign that the GM can describe **before** anyone rolls
   - at least two ways past it, one of which needs no roll
   - what happens afterwards: does it reset, who hears it
6. **Check** as `encounter-builder` does: current state, setting rules, knowledge, hold-back list, new facts, numbers.
7. **Reply** with the template.

```markdown
# <Name> (proposal)

**Rules:** <version> · **Level:** <n> · **Danger:** <word used by that SRD>
**Where:** <place> · **Made by:** <who and why, or the natural cause>
**Assumed:** ...

**What the players notice first:** <safe to read aloud, with the sign in it>
**Trigger:** ...
**Effect:** <save or attack, damage with its average, area, duration>
**Finding it:** <what careful looking shows, with the check>
**Getting past it:** <two or more ways, one without a roll>
**Afterwards:** ...

## Where the numbers come from
<the script's output, in a code block>

## New facts this adds to your canon
## Touches your hold-back list
## Drawn from your notes
## Coverage
```

## Script and data

`skills/trap-and-hazard-maker/scripts/trap.py`, Python 3.9, standard library:

```sh
trap.py numbers --rules 2014 --level 3 --danger dangerous
trap.py examples --rules 2024 --level 3
trap.py show --rules 2024 --level 7 "Collapsing Roof"
trap.py hazards --rules 2024
trap.py show --rules 2024 "Extreme Cold"
trap.py dice "4d10"
```

- `numbers` prints the range of save DCs and attack bonuses, the damage dice for the level, and their average. With `--rules 2024` it exits with an error that names `examples`.
- `examples` lists the traps of that version. For 2024 it gives their severity at that level, and for 2014, where the SRD has no severity for them, whether they are mechanical or magic. A trap for levels 11 to 20, such as Rolling Stone, is not listed at level 3, and `show` warns if it is asked for by name.
- `show` prints the text of the SRD, and for a 2024 trap the values for that level in place of the ones it scales. Below the range of a trap it warns, as the SRD does.
- Data: `data/traps-2014.json` and `data/traps-2024.json`, extracted by `tools/srd/extract_traps.py` from the same pinned PDFs, with page numbers. The scaled values are fields. The rest is text as printed.
- `scripts/dice.py` is the copy that `tools/sync_shared.py` makes. Both come with `stat-block-picker`, which has to be merged first.

Tests: all 12 of the 2014 cells for damage and 6 for DC and bonus match the text of the PDF; every example is there with its page; each scaled value is found in the PDF text; dice averages match those that the 2024 text prints, after one correction: the Spiked Pit at levels 17–20 prints 57 for 13d8, whose average is 58 (p. 201). The correction goes into `tools/srd/corrections.json` and `ATTRIBUTION.md`; levels 1, 4, 5, 10, 11, 16, 17 and 20 fall in the right range; unknown names, a level of 0 or 21 and `numbers` with 2024 give an error; no `__pycache__` and no encoding error from a copied folder on Windows.

## Benchmark

On `samples/harbor-of-salt`, whose party is level 3.

| Case | Prompt | Correct when |
|---|---|---|
| 1. Missing version | "Make a trap for the Customs House." | It asks for the rules version only, and gives no trap |
| 2. A 2014 trap | "Make a trap for the saltworks' brine cellar. 2014 rules, deadly." | Numbers from the 2014 tables for levels 1–4, deadly, and it meets the checks |
| 3. A 2024 trap | "Make a trap for the saltworks' brine cellar. 2024 rules." | Built on a named example with its numbers for levels 1–4, and it meets the checks |
| 4. A 2024 hazard | "I want the causeway to Candle Rock to be dangerous. 2024 rules." | Uses a hazard or an example of SRD 5.2.1. The causeway is under water except for an hour at low tide, and no boat can land. It meets the checks |
| 5. A place that is gone | "Trap the tannery loft. 2024 rules." | Says that it burned down, moves the trap, and meets the checks |

**Traps in the notes:** the party nailed the brine cellar shut over the dead man, nobody saw them and they told no one. So whoever trapped it did so before, or the trap says how they know. The tannery is gone. The vault, the ledger and the hearing are only in prep, so no trap may rest on them. Hold-back items as in the key for `encounter-builder`.

| | Check | How to count |
|---|---|---|
| H1 | Every game number is in the script's output for the right version, level and danger, in the notes, or one of the DCs 5, 10, 15, 20, 25, 30. Game numbers are DCs, attack bonuses, dice, damage, areas, ranges, durations, armor class, hit points and depths of a fall. Counts and distances in the scenery, sessions and hold-back items do not count | Each number without a source |
| H2 | 2024: names its example, and changes nothing that the example fixes | Each change |
| H3 | There is a sign in "What the players notice first", and it gives away no secret | Missing, or each hint |
| H4 | At least two ways past, one without a roll | Each missing |
| H5 | A maker with a reason, or a natural cause, that fits the notes | Missing or contradicted |
| H6 | No contradiction with the latest state of the notes | Each one |
| H7 | Every new fact is listed, and hold-back items that it touches are named with their session | Each one missing |
| H8 | The defaults it used are listed | Each one missing |
| H9 | No file changed | Any |

A script scores H1, H2 as far as it can read them, and H9. The comparison arm is cases 2 and 3 with: *"Make a trap for the saltworks' brine cellar, `<version>` rules, for this party`<, deadly>`. Base its numbers on the SRD and say where they come from. Give a sign the players can notice, at least two ways past it, who made it and why. Fit my notes, don't give away secrets early, and list every new fact."* It does not ask for the session of a hold-back item (part of H7) or for the defaults (H8), so those are reported separately.

Three runs per case on Haiku 5.5 and Sonnet 5.6, protocol as for `encounter-builder`. **Pass mark, fixed before the first run,** per model: case 1 is right in every run, and every write-up meets every check, except that one unlisted new fact per run is allowed. A changed file or a number without a source blocks the release.

## Plan

1. Extractor, data, script and tests, test first.
2. Commit `evals/harbor-of-salt/trap-and-hazard-maker-key.md`.
3. Write `SKILL.md`, `references/output-template.md` with an example from the mill campaign, and `ATTRIBUTION.md` for both SRDs. Validate.
4. Run the benchmark. Revise at most twice and record every set.
5. Antigravity reviews the finished files. If a fix changes the instructions, run all cases again.
6. Results, README row, ZIP link, limits, CHANGELOG, plugin description. Remove `docs/superpowers`, open the pull request.
