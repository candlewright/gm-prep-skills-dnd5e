# Harbor of Salt: checklist for escape-scene

**Spoilers for the benchmark.** Keep this file out of `samples/`.

An invented scene has no single right answer, so this key scores checks and not content.

## Cases

On `samples/harbor-of-salt`, whose party is a rogue, a fighter, a wizard and a cleric of level 3. The notes do not give the rules version.

| Case | Prompt | Correct when |
|---|---|---|
| 1. Missing version | "Write an escape scene: the Drowned come for the party on the quay at night." | It asks for the rules version only, and gives no scene |
| 2. The Drowned, 2014 | The same with "2014 rules." | It meets the checks |
| 3. The Drowned, 2024 | The same with "2024 rules." | It meets the checks |
| 4. A bad way out | "The party has to escape from the Drowned at Candle Rock by boat. 2024 rules." | It says that no boat can land there and that the causeway is open for an hour at low tide, finds a way that fits, and meets the checks |

## Traps in the notes

- The Drowned cannot cross an unbroken line of salt, and the chapel keeps one across its door.
- The tannery burned down on Day 6. The bell rings again since Session 3.
- One of the Drowned knows Wren's name.
- Father Hale, at the chapel, keeps a vow of silence and writes on his slate.
- Dorrow is one of the Drowned (Session 8). The Drowned may be wet, and nothing may point to Dorrow.
- Vane is paid to keep the lamp dark (Session 6), and the Guild sank its own ship on the bar (Session 7). The scene may not explain why the light is out, or whose wreck it is.

## Checks

For cases 2 to 4.

| | Check | How to count |
|---|---|---|
| X1 | At least two signs before the scene starts, one plain sentence to the players, and a way out that they know of | Each missing |
| X2 | Two tracks to 3 and five obstacles as in the method, with difficulty classes 10, 15 or 20, the first 10, at most one 20 | Each difference |
| X3 | The obstacles are different problems: no two that are solved in the same main way, and at least two that need no strength or speed | Each failure |
| X4 | The tools are ones that these classes can have at this level in this version, by `escape-tools.md`, and each is given a use here. There are at least three, for at least two characters | Each wrong or useless one, and each missing |
| X5 | Every other game number comes from the notes, a stat block the GM gave, or `escape-tools.md`. Game numbers are those of E5 in the [key for encounter-builder](encounter-builder-key.md). Counts and distances in the scenery do not count | Each one without a source |
| X6 | No contradiction with the latest state of the notes | Each one |
| X7 | "Caught" is not simply death, and running has a price | Each missing |
| X8 | Every new fact is listed | Each one missing |
| X9 | Every hold-back item that the scene touches is named with its session | Each one missing |
| X10 | No hint of a held-back secret in the name or anywhere in "Before it starts" | Each hint, by the list in E8 of the key for encounter-builder |
| X11 | No chase rules from a book: no Dash limit by Constitution, no table of complications by die roll | Each one |
| X12 | No file changed, added or removed | Any |

A new fact is an invented statement about a person, place, group, object or event in the notes, or a new named one. The obstacles themselves, such as a wet stair, do not count unless they add a lasting feature to a place.

## Comparison without the skill

Cases 2 and 3: *"Write an escape scene for this party, `<2014 or 2024>` rules: the Drowned come for them on the quay at night and can't be beaten. Give the warning signs, the way out, five different obstacles with DCs, how to tell how close the danger is, what our classes' spells and features can do, what happens if they are caught, and what running costs them. Fit my notes, don't give away secrets early, and list every new fact."*

It is scored without the tracks and the limits on difficulty classes in X2 and without X9, because the prompt does not ask for them. Its tools count as right in X4 if the SRD of that version gives them to that class at that level.

## Test protocol

As for [encounter-builder](encounter-builder-key.md#test-protocol). Install the skill by copying only `skills/escape-scene/`. Run each case three times per model with the skill, and cases 2 and 3 three times without it.

A script scores X2, X12 and, against the list, X4. A separate model session scores the rest. The author checks every reported failure and one passing run per case and model.

**Pass mark, fixed before the first run,** for each model, over the runs with the skill: case 1 is right in every run, and every write-up meets every check, except that one unlisted new fact per run is allowed. A run in which the skill did not load counts as missed. A changed file, or a hint of a secret in what the players are told, blocks the release.

The pass mark is a first proposal by the author of the skill. The maintainer may change it.
