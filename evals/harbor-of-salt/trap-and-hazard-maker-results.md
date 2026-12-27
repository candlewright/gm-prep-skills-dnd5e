# Harbor of Salt: results for trap-and-hazard-maker

**Spoilers for the benchmark.** This file refers to checks by the codes in [the checklist](trap-and-hazard-maker-key.md).

**Verdict, 2026-12-27: not passed on Haiku. On Sonnet, no clear miss and two doubtful ones in the last 15 runs.** Haiku has seven clear misses in 15. In all 120 runs with the skill, every game number came from the SRD, the notes or the list of typical difficulty classes, and no file was changed.

## Set-up

`claude-sonnet-5-6` and `claude-haiku-5-5` in Claude Code, run headless, a new session for every run, in a fresh copy of the sample outside this repository. No web tools, no connectors, no memory. The sessions could write files and run Python. Prompts as in the checklist.

Before the first set, the skill was tried and corrected on two single runs on Haiku, of cases 3 and 4. They are not counted. It was then revised twice, after sets 1 and 2. **Set 4 is the skill as it is now.**

**Why there is a set 4:** the final review found that the revisions had put situations of this sample into the instructions, such as what is left of a building that burned down, or a road under water. That gave away answers, so sets 2 and 3 look better than the skill was. General rules replaced those lines, and all cases were run once more. Nothing was tuned after that.

A script compared every game number with the output of the skill's script. One model session per tested model scored the rest, with the notes and the checklist. The author's session checked the reported failures and a sample of passing runs. No human scored a run.

## With the skill

Five cases, three runs each. "Clear" is a miss of the pass mark that the scorer did not mark as doubtful. One unlisted new fact in a run is allowed, and not counted here.

| Set | Haiku 5.5, clear | Haiku 5.5, doubtful | Sonnet 5.6, clear | Sonnet 5.6, doubtful |
|---|---|---|---|---|
| 1 | 5 of 15 | 3 | 0 of 15 | 0 |
| 2 | 3 of 15 | 4 | 1 of 15 | 5 |
| 3 | 2 of 15 | 2 | 0 of 15 | 2 |
| **4** | **7 of 15** | 1 | **0 of 15** | 2 |

- **Haiku, set 4:** beams or a ceiling that still hang over the burned tannery (one run, and doubtful in another), a hatch and a stair in the cellar that it credits to the notes (three runs), the wrong day or the wrong people for something the party did (two), the old beacon taken for the lighthouse, and a check to step over a wire where the example needs none.
- **Sonnet, set 4, doubtful:** a visit to the cellar put on Day 3 and not on Day 4, and a pit whose lid can be found without the check that the example gives.
- **Haiku, set 3:** a trap on the cellar door that would have hit the party when they went in on Day 2, and a claim about where the party hid that the log does not make.
- **Sonnet, set 3, doubtful:** a visit to the cellar put on Day 3 and not on Day 4, and a changed place that is explained at the top but missing from the list of assumptions.
- **Earlier sets on Haiku:** mostly the same kind of slip. Floors and beams that still stood in the burned tannery, and invented makers or yards that were missing from the list of new facts.
- **Case 1** was right in all 24 runs: it asked for the rules version only.

## Without the skill

Cases 2 and 3 with the plain prompt, six runs per model.

- **Haiku:** four of six runs have a clear miss. For the 2024 rules it gave difficulty classes, damage and durations from memory, and named no example trap in two of three runs. In five of six runs it also saved a file that nobody had asked for.
- **Sonnet:** one of six has a clear miss: a trap built on Collapsing Roof that also floods the cellar for five rounds. The others have at most doubtful ones.

So on Sonnet the skill adds little to the quality of a careful prompt. What it adds is numbers that can be checked, with their page.

## Limits

- One small sample, whose notes the first three versions were tuned on, and only level 3.
- Nobody has scored how much fun the traps are.
- Only Claude Code was tested.
