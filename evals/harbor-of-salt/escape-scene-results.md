# Harbor of Salt: results for escape-scene

**Spoilers for the benchmark.** This file refers to checks by the codes in [the checklist](escape-scene-key.md).

**Verdict, 2026-12-27: not passed on either model, and far from it on Haiku.** In the last 12 runs, Haiku has eight with a clear miss, and Sonnet two. One of those on Sonnet announced the scene and stopped without writing it. In all 72 runs with the skill, no hold-back secret was given away in what the players hear, and no file was changed.

## Set-up

`claude-sonnet-5-6` and `claude-haiku-5-5` in Claude Code, run headless, a new session for every run, in a fresh copy of the sample outside this repository. No web tools, no connectors, no memory. The sessions could write files and run Python. Prompts as in the checklist.

Before the first set, the skill was tried once on Haiku, with case 3. That run is not counted. It was then revised twice, after sets 1 and 2. **Set 3 is the skill as it is now.** A script checked the tracks, the difficulty classes and the tools against the skill's list. One model session per tested model scored the rest, with the notes and the checklist. The author's session read the reported failures. No human scored a run.

## With the skill

Four cases, three runs each. "Clear" is a miss that the scorer did not mark as doubtful.

| Set | Haiku 5.5, clear | Haiku 5.5, doubtful | Sonnet 5.6, clear | Sonnet 5.6, doubtful |
|---|---|---|---|---|
| 1 | 10 of 12 | 0 | 2 of 12 | 3 |
| 2 | 9 of 12 | 0 | 2 of 12 | 3 |
| **3** | **8 of 12** | 0 | **2 of 12** | 3 |

- **What always held:** every finished scene had the two tracks and five obstacles with the difficulty classes of the method, and every tool was one that the character's class can have at that level in that version.
- **A scene that never came:** one Sonnet run in set 2 and one in set 3 ended with a line such as "the scene, coming next". The skill tells it not to.
- **Haiku, set 3:** small errors about the notes, such as a wrong day or the cleric's level (five runs), new facts that are missing from the list, a silence that moves with the party, and a hold-back item that is not named.
- **Sonnet, set 3:** besides the missing scene, two obstacles in one run that have the same answer.
- **Set 1 on Haiku:** new facts missing from the list in nearly every run, and one run that assumed the 2014 rules because it had written that into its own call of the skill. The list now has groups. The first version of the groups asked how many pursuers there are, so in set 2 Haiku invented a number in most runs. That is gone, except for one run.

## Without the skill

Cases 2 and 3 with the plain prompt, six runs per model. None is without a miss, and only one, on Sonnet, has a doubtful one alone.

- **Haiku:** damage, speeds or difficulty classes from memory in five of six runs, and tools that the class does not have or that do nothing in the scene.
- **Sonnet:** the chase rules of the 2014 book in two runs, invented numbers for the pursuers, and a subclass that the free rules don't have.

## Limits

- One small sample, whose notes the wording was tuned on, and only level 3.
- Nobody has played one of these scenes at a table, so the method itself is untested.
- Only Claude Code was tested.
