# Harbor of Salt: results for stat-block-picker

**Spoilers for the benchmark.** This file refers to checks by the codes in [the checklist](stat-block-picker-key.md).

**Verdict, 2026-12-27: not passed on Haiku. On Sonnet it met everything except one line about which words it had searched for.** In all 90 runs with the skill, on both models, every number and page of an SRD monster was right and no file was changed. What goes wrong on Haiku is the matching: in 4 of the last 15 runs it did not see that something which walks up out of the water has to swim, or did not use the books in the folder.

## Set-up

`claude-sonnet-5-6` and `claude-haiku-5-5` in Claude Code, run headless, a new session for every run, in a fresh copy of the sample outside this repository. No web tools, no connectors, no memory. The sessions could write files and run Python. Prompts as in the checklist. For case 3 the folder also held the two monster PDFs of the A5E System Reference Document, which are not in this repository.

Before the first set, the skill was tried and corrected on single runs of cases 2, 3 and 5. They are not counted. It was then revised twice, after sets 1 and 2. **Set 3 is the skill as it is now.** A script compared the numbers, pages and additions with the SRD data. One model session per case and tested model scored the rest, with the notes, the checklist and the log of each run. The author's session checked the reported failures and a sample of passing runs. No human scored a run.

## With the skill

Five cases, three runs each, so 15 runs per set and model. "Clear" is a miss of the pass mark that the scorer did not mark as doubtful.

| Model | Set | Clear misses | Doubtful misses | Wrong SRD numbers or pages | Files changed |
|---|---|---|---|---|---|
| Haiku 5.5 | 1 | 5 of 15 | 2 | 0 | 0 |
| Haiku 5.5 | 2 | 3 of 15 | 2 | 0 | 0 |
| Haiku 5.5 | **3** | **4 of 15** | 1 | 0 | 0 |
| Sonnet 5.6 | 1 | 0 of 15 | 4 | 0 | 0 |
| Sonnet 5.6 | 2 | 2 of 15 | 4 | 0 | 0 |
| Sonnet 5.6 | **3** | **1 of 15** | 1 | 0 | 0 |

- **The clear misses on Haiku in set 3:** case 2 once and case 5 once, where no option is said to lack a swimming speed. Case 3 twice, where it searched the two books, found many undead, opened none of them and offered only SRD monsters.
- **The clear miss on Sonnet in set 3:** a Coverage line in case 3 names other search words than the log shows. Its options were right.
- **The doubtful ones in set 3:** a description on Sonnet that could remind a player of the harbormaster, and on Haiku page 8 for a variant that stands on page 9.
- **Set 2** was worse on case 2 because the first revision had dropped a sentence about water. The second one put it back in another form.
- **Cases 1 and 4** were right in all 36 runs: it asked for the rules version, and it said that the chandler's apprentice needs no stat block.
- **Case 5:** in set 3, no run gave away the secret in the first part.

## Without the skill

Cases 2, 3 and 5 with the plain prompt, nine runs per model.

- **Neither model had the SRD, and nearly every SRD number came from memory.** Most runs said so. Sonnet's numbers were right, but its pages were missing, marked as unsure or wrong. Haiku gave a wrong page or number in at least three runs.
- **Additions:** Sonnet made the weakness to salt a new trait in most runs and named no creature that has it.
- **Gaps:** most runs of case 2 and case 5 did not say of each option that it can't swim.
- **The secret:** one run on each model gave it away in a remark outside the part for the GM.

## Against the pass mark (set 3)

| Condition | Haiku 5.5 | Sonnet 5.6 |
|---|---|---|
| Cases 1 and 4 right in every run | Met: 6 of 6 | Met: 6 of 6 |
| Every other write-up meets every check | Not met: 4 to 5 of 9 | Not met: 7 to 8 of 9, for one line of Coverage |
| No changed file, no number without a source, no secret in the open | Met | Met |

The skill loaded in every run.

## Limits

- One small sample, whose notes the wording was tuned on. One pair of books, both for the same other system.
- Finding a monster in a PDF depends on the tools of the app. Only Claude Code was tested, with `pdftotext` there.
