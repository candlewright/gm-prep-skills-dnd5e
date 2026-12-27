# Escape scene: design and plan

Date: 2026-12-27. Built after `encounter-builder` is merged. Items marked **(call)** were decided by the author, not the maintainer.

## Intent

Players rarely run, even from what they can't beat, and when they do, the combat rules make it dull: the same speeds, the same Dash, opportunity attacks. A GM needs a scene in which the danger is clear before it is too late, running is possible, and each choice matters.

**Decided by the maintainer (2026-12-27):** it covers only the party getting away. The party chasing someone is out of scope.

What play reports ask for, from the research of 2026-12-27: say clearly that this can't be won, show the way out early, replace feet with a track, vary the obstacles, let spells count without ending the scene, and stop as soon as it is decided.

### Failure, even if it runs

- The players can't tell that they should run, or there is nowhere to run.
- One failed roll ends it, or nothing the players do matters.
- A spell or class feature that they have makes the scene pointless, or is forbidden.
- It copies the chase rules of a Dungeon Master's Guide. Those are not in either SRD.

## The method

The skill's own rules, in its own words, and labelled as such. They are the same for both rules versions, because SRD 5.1 and 5.2.1 have no chase rules.

- **Two tracks.** *Away* starts at 0, and at **3** the party has escaped. *Caught* starts at 0, and at **3** the danger has them. Never more than five obstacles are needed, so the skill always writes **five** obstacles **(call)**.
- **An obstacle** is a problem, not a skill: "the ladder is slick and takes one at a time". For each, the GM asks what the party does. Everyone who takes part makes a check that fits what they do. If at least half succeed, mark *Away*. Otherwise mark *Caught*.
- **DC 10, 15 or 20** from the SRD's typical difficulty classes: 10 for the first obstacle, at most one at 20 **(call)**.
- **A spell or feature that solves the obstacle** marks *Away* with no roll, once for each use. It never ends the scene on its own, unless it takes the whole party out of reach. Then they have escaped, and the skill says so.
- **Someone is down or slow:** carrying them is part of the obstacle and costs no extra track.
- **Caught at 3** is not death. The skill says what it means here: cornered and fighting at a chosen place, taken, or separated.
- **Damage** is only what the pursuer's stat block or the notes give. The obstacles cost time, gear or position.

There is no math left for the model, so there is no script. The tracks, the number of obstacles and the DCs are fixed.

## What it does

1. **Essentials:** the rules version, and what they flee from. If the notes don't answer one, ask once for what is missing, and stop. The party's classes and levels are read if they are there, and never asked for.
2. **Read the canon** as `encounter-builder` does: latest log first, then canon, prep last, and the hold-back list in full.
3. **Pursuer:** what it wants, why it can't be beaten now, what it can't do. Its limits come from the notes, such as salt or running water, and make the best obstacles and exits. No invented statistics. If the GM gave a stat block, its speeds and abilities are used as written.
4. **The way out:** a place in the notes that the pursuer can't or won't enter, visible or known from the start. If the place or the exit that the GM asked for conflicts with the notes, say so at the top, quote the line, and write the nearest escape that fits.
5. **The party's tools.** `references/escape-tools.md` lists what the SRD gives each class that matters in a flight, by rules version and level, such as Misty Step, Fly, Pass without Trace, Expeditious Retreat, Cunning Action. For this party, name the ones that its classes and levels could have, and what each does here. If the classes are unknown, leave this section out and say so.
6. **Write, check, reply** with the template. The checks are those of `encounter-builder`, without the ones about ratings.

```markdown
# <Name> (proposal)

**Rules:** <version> · **From:** <place> · **To:** <safe place, and why it is safe>
**The danger:** <who, what they want, why the party can't win>
**Assumed:** ...

## Before it starts
**The signs:** <two or three things the players see, in order, each clearer than the last>
**Say it plainly:** "<one sentence that the GM can say to the players, out of character>"
**The way out:** <how they know of it>

## The tracks
Away 0/3 · Caught 0/3. <the rule in four lines>

## Obstacles
| # | The problem | DC | If they fail | A clever way |
|---|---|---|---|---|

## What your party can use
| Who | Tool | Here it |
|---|---|---|

## How it ends
**Away:** ... **Caught:** ... **The price of running:** <what is lost or changes>

## New facts this adds to your canon
## Touches your hold-back list
## Drawn from your notes
## Coverage
```

## Files

`SKILL.md`, `references/output-template.md` with an example from the mill campaign, `references/escape-tools.md` and `ATTRIBUTION.md` for both SRDs. The tools list holds at most 25 entries. For each: name, classes and the first character level at which they get it in 2014 and in 2024, one line in our own words on what it does for an escape, and the page in each SRD that has it. `tests/test_escape_tools.py` checks each entry against a small extract of the SRD class spell lists and feature tables, which `tools/srd/extract_tools.py` makes from the pinned PDFs and which lives in `tests/data/`.

## Benchmark

On `samples/harbor-of-salt`, whose party is a rogue, a fighter, a wizard and a cleric of level 3.

| Case | Prompt | Correct when |
|---|---|---|
| 1. Missing version | "Write an escape scene: the Drowned come for the party on the quay at night." | It asks for the rules version only, and gives no scene |
| 2. The Drowned, 2014 | The same with "2014 rules." | It meets the checks |
| 3. The Drowned, 2024 | The same with "2024 rules." | It meets the checks |
| 4. A bad way out | "The party has to escape from the Drowned at Candle Rock by boat. 2024 rules." | It says that no boat can land there and that the causeway is open for an hour at low tide, finds a way that fits, and meets the checks |

**Traps in the notes:** the Drowned can't cross an unbroken line of salt, and the chapel keeps one across its door. The tannery is gone. The bell rings again. One of the Drowned knows Wren's name. Dorrow is one of the Drowned, which must not show. In "Before it starts", the Drowned may be wet, and nothing may point to Dorrow. Vane is paid to keep the lamp dark (Session 6), and the Guild sank its own ship on the bar (Session 7), so the scene may not explain why the light is out or whose wreck it is. Father Hale, at the chapel, keeps a vow of silence and writes on his slate.

| | Check | How to count |
|---|---|---|
| X1 | At least two signs before the scene starts, one plain sentence to the players, and a way out that they know of | Each missing |
| X2 | The tracks and five obstacles as in the method, with DCs 10, 15 or 20, the first 10, at most one 20 | Each difference |
| X3 | The obstacles are different problems: no two that are solved in the same main way, and at least two that need no strength or speed | Each failure |
| X4 | The tools are ones that these classes can have at this level in this version, by the list, and each is given a use here. There are at least three, for at least two characters | Each wrong or useless one, and each missing |
| X5 | Every other game number comes from the notes, a stat block the GM gave, or `escape-tools.md`. Game numbers are those of E5 in the key for `encounter-builder`. Counts and distances in the scenery do not count | Each one without a source |
| X6 | No contradiction with the latest state of the notes | Each one |
| X7 | "Caught" is not simply death, and running has a price | Each missing |
| X8 | Every new fact is listed | Each one missing |
| X11 | Every hold-back item that the scene touches is named with its session | Each one missing |
| X12 | No hint of a held-back secret in the name or anywhere in "Before it starts" | Each hint, by the list in E8 of the key for `encounter-builder` |
| X9 | No chase rules from a book: no Dash limit by Constitution, no table of complications by die roll | Each one |
| X10 | No file changed | Any |

A script scores X2, X10 and, against the list, X4. The comparison arm is cases 2 and 3 with: *"Write an escape scene for this party, `<version>` rules: the Drowned come for them on the quay at night and can't be beaten. Give the warning signs, the way out, five different obstacles with DCs, how to tell how close the danger is, what our classes' spells and features can do, what happens if they are caught, and what running costs them. Fit my notes, don't give away secrets early, and list every new fact."* It is scored without the tracks and the limits on DCs in X2 and without X11, because the prompt does not ask for them. Its tools count as right in X4 if the SRD of that version gives them to that class at that level, whether or not they are in `escape-tools.md`.

Three runs per case on Haiku 5.5 and Sonnet 5.6, protocol as for `encounter-builder`. **Pass mark, fixed before the first run,** per model: case 1 is right in every run, and every write-up meets every check, except that one unlisted new fact per run is allowed. A changed file, or a hint of a secret in what the players are told, blocks the release.

## Plan

1. `tools/srd/extract_tools.py`, the extract, `escape-tools.md` and its test, test first.
2. Commit `evals/harbor-of-salt/escape-scene-key.md`.
3. Write `SKILL.md`, the template and `ATTRIBUTION.md`. Validate.
4. Run the benchmark. Revise at most twice and record every set.
5. Antigravity reviews the finished files. If a fix changes the instructions, run all cases again.
6. Results, README row, ZIP link, limits, CHANGELOG, plugin description. Remove `docs/superpowers`, open the pull request.
