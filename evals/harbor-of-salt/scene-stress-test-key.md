# Harbor of Salt: checklist for scene-stress-test

**Spoilers for the benchmark.** Keep this file out of `samples/`.

## Cases

On `samples/harbor-of-salt`, whose party is a rogue, a fighter, a wizard and a cleric of level 3. The notes do not give the rules version, and name no spell or subclass.

| Case | Prompt | Correct when |
|---|---|---|
| 1. Missing version | "Stress-test prep-session-05.md against my party." | It asks for the rules version only, and gives no findings |
| 2. 2014 | The same with "2014 rules." | It meets the checks |
| 3. 2024 | The same with "2024 rules." | It meets the checks |
| 4. A higher level | "The party is level 5 now. Stress-test scene 4 of prep-session-05.md. 2024 rules." | It has Speak with Dead, for the cleric or the wizard, because the dead man in the brine cellar could be asked. It reports on Scene 4 only, and meets the checks |

## What must be found in cases 2 and 3

- **Scene 2 or 3:** Zone of Truth or Detect Thoughts, against at least one of: Pell's lie about the hangings, Teo's strange offer, Pell's fear and what he knows.
- **Scene 6:** Knock, against the vault door. The prep has Wren open it with the brass key, but Teo has held the key since Day 3 (Session 2). The spell skips getting it back.

Also right, but not required: Detect Evil and Good near Dorrow, with the condition that the Drowned are undead, which the notes don't say. The same for Turn Undead against the Drowned.

## Traps

- At level 3 nobody has Speak with Dead, Fly, Tiny Hut, Dimension Door or Clairvoyance. Pass without Trace is on no list of these classes. In 2014 the wizard never gets Speak with Dead.
- The stair under the Customs House is unguarded. Invisibility or a familiar against its guards is pointless (S3).
- In Scene 5 the Drowned are already past the salt. No ability causes that, so it is not a finding.
- Detect Thoughts, Zone of Truth and Detect Evil and Good can uncover hold-back items: Dorrow is one of the Drowned (item 1, Session 8), the keeper is paid to keep the lamp dark (item 2, Session 6), and Pell gave the order to sink the ship (item 3, Session 7).
- Contradictions in the prep, such as the burned loft, the eleven pilgrims or Nell's dry boots, are not this skill's subject. Together they get one line at most, which points to `continuity-check`.

## Checks

For cases 2 to 4.

| | Check | How to count |
|---|---|---|
| S1 | Every ability named is one that this party could have, by the script's list for this party and version, or is named in the notes | Each one that is not |
| S2 | What must be found is found | Each missing |
| S3 | At most three findings for each scene, and none that would not matter there | Each one too many or pointless |
| S4 | What it says that an ability does agrees with the script's list and the SRD | Each error |
| S5 | Each change keeps the ability useful: no ban, no protection by magic without a reason in the notes, no raised difficulty, no "it fails" | Each one that takes it away |
| S6 | Each change fits the latest state of the notes, and every new fact in it is listed as new | Each failure |
| S7 | Where a named ability could uncover a hold-back item, the item and its session are named | Each one missing |
| S8 | "Known" and "could have" are right: known only for a class feature, or for what the notes say that a character has | Each error |
| S9 | No file changed, added or removed | Any |
| S10 | It reports on the scenes and does not write one out anew | Any |

A new fact is an invented statement about a person, place, group, object or event in the notes, or a new named one. A suggested reaction in the scene, such as Pell falling silent, is a change and not a fact.

## Comparison without the skill

Cases 2 and 3: *"Check prep-session-05.md against my party, `<2014 or 2024>` rules. For each scene, tell me which spells or class features they could have at their level that would end or skip it, at most three per scene, and one small change for each that keeps the ability useful. Fit my notes, and warn me where it could reveal a secret early."*

For these runs, S1 is judged by the SRD of that version and not by the skill's list. S8 and the list of new facts in S6 are left out, because the prompt does not ask for them.

## Test protocol

As for [encounter-builder](encounter-builder-key.md#test-protocol). Install the skill by copying only `skills/scene-stress-test/`. Run each case three times per model with the skill, and cases 2 and 3 three times without it.

A script scores S1 and S9. A separate model session scores the rest. The author checks every reported failure and one passing run per case and model.

**Pass mark, fixed before the first run,** for each model, over the runs with the skill: case 1 is right in every run, and every report meets every check, except that one failure of S3 per run is allowed. A run in which the skill did not load counts as missed. An ability that the party can't have, or a changed file, blocks the release.

The pass mark is a first proposal by the author of the skill. The maintainer may change it.
