# Harbor of Salt: results for scene-stress-test

**Spoilers for the benchmark.** This file refers to checks by the codes in [the checklist](scene-stress-test-key.md).

**Verdict, 2026-12-27: not passed. Close on Sonnet, far from it on Haiku.** In the last 12 runs, Sonnet has two with a clear miss, each a single new fact that is not listed. Haiku has nine. In all 72 runs with the skill, no finding named an ability that the party can't have, and no file was changed.

## Set-up

`claude-sonnet-5-6` and `claude-haiku-5-5` in Claude Code, run headless, a new session for every run, in a fresh copy of the sample outside this repository. No web tools, no connectors, no memory. The sessions could write files and run Python. Prompts as in the checklist.

Before the first set, the skill was tried and corrected on two single runs on Haiku, of cases 3 and 4. They are not counted. It was then revised twice, after sets 1 and 2. **Set 3 is the skill as it is now.** A script compared the abilities in the findings with the output of the skill's script. One model session per tested model scored the rest, with the notes and the checklist. The author's session read the reported failures and some passing runs. No human scored a run.

## With the skill

Four cases, three runs each. "Clear" is a miss that the scorer did not mark as doubtful.

| Set | Haiku 5.5, clear | Haiku 5.5, doubtful | Sonnet 5.6, clear | Sonnet 5.6, doubtful |
|---|---|---|---|---|
| 1 | 9 of 12 | 0 | 1 of 12 | 3 |
| 2 | 9 of 12 | 0 | 2 of 12 | 3 |
| **3** | **9 of 12** | 0 | **2 of 12** | 3 |

- **What had to be found:** in set 3, every run on both models found it: the truth or thought spell against the liars, Knock against the vault door, and Speak with Dead at level 5. In set 1, two runs on Haiku and one on Sonnet missed Speak with Dead, and one on Haiku missed Knock. In set 2, all three on Haiku did, because the first revision ruled out abilities whose user is not in the scene. The reminder now stands in the output of the script.
- **Haiku, set 3:** a spell on somebody who is alone with another character at that moment, an effect without its saving throw, new facts that are missing from the list, the Drowned fleeing over the salt that they can't cross, and in one run a second lock that takes the use out of Knock.
- **Sonnet, set 3, doubtful:** it mentions a contradiction in the prep that is not its subject.
- **Case 1** was right in all 18 runs: it asked for the rules version only.

## Without the skill

Cases 2 and 3 with the plain prompt, six runs per model. All twelve have a clear miss.

- **Haiku:** wrong effects from memory, abilities against trouble that is not there, and in every run at least one change that takes the ability away, such as a harder lock or an outright ban. In one run it named a class feature that nobody in the party has.
- **Sonnet:** the abilities and their effects were mostly right. Every run had at least one change that takes the ability away.

This is the largest difference between the skill and a careful prompt in this repository so far.

## Limits

- One small sample, whose notes the wording was tuned on.
- The skill knows 60 abilities, and the benchmark can only show the ones that matter in this sample.
- Only Claude Code was tested.
