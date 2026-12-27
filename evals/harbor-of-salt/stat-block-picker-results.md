# Harbor of Salt: results for stat-block-picker

**Spoilers for the benchmark.** This file refers to checks by the codes in [the checklist](stat-block-picker-key.md).

**Verdict, 2026-12-27: not passed on either model, and far from it on Haiku.** In the last 15 runs, Haiku has eight with a clear miss and Sonnet two. In all 120 runs with the skill, every number and page of an SRD monster was right and no file was changed. What goes wrong is the matching: they often don't see that something which walks up out of the water has to swim, and Haiku does not always use the books in the folder.

## Set-up

`claude-sonnet-5-6` and `claude-haiku-5-5` in Claude Code, run headless, a new session for every run, in a fresh copy of the sample outside this repository. No web tools, no connectors, no memory. The sessions could write files and run Python. Prompts as in the checklist. For case 3 the folder also held the two monster PDFs of the A5E System Reference Document, which are not in this repository.

Before the first set, the skill was tried and corrected on single runs of cases 2, 3 and 5. They are not counted. It was then revised twice, after sets 1 and 2. **Set 4 is the skill as it is now.**

**Why there is a set 4:** the final review found that both revisions had put situations of this sample into the instructions, such as a creature that comes up out of the water. That gave away answers, so sets 2 and 3 look better than the skill was. General rules replaced those lines, and all cases were run once more. Nothing was tuned after that.

A script compared the numbers, pages and additions with the SRD data. One model session per case and tested model scored the rest, with the notes, the checklist and the log of each run. The author's session checked the reported failures and a sample of passing runs. No human scored a run.

## With the skill

Five cases, three runs each, so 15 runs per set and model. "Clear" is a miss of the pass mark that the scorer did not mark as doubtful.

| Model | Set | Clear misses | Doubtful misses | Wrong SRD numbers or pages | Files changed |
|---|---|---|---|---|---|
| Haiku 5.5 | 1 | 5 of 15 | 2 | 0 | 0 |
| Haiku 5.5 | 2 | 3 of 15 | 2 | 0 | 0 |
| Haiku 5.5 | 3 | 4 of 15 | 1 | 0 | 0 |
| Haiku 5.5 | **4** | **8 of 15** | 2 | 0 | 0 |
| Sonnet 5.6 | 1 | 0 of 15 | 4 | 0 | 0 |
| Sonnet 5.6 | 2 | 2 of 15 | 4 | 0 | 0 |
| Sonnet 5.6 | 3 | 1 of 15 | 1 | 0 | 0 |
| Sonnet 5.6 | **4** | **2 of 15** | 1 | 0 | 0 |

- **Swimming, set 4:** case 2 failed in all three runs on Haiku and in two on Sonnet. Either no option was said to lack a swimming speed, or none got one as a house change. Sonnet suggested breathing water instead.
- **The other clear misses on Haiku in set 4:** case 3 in all three runs. One offered nothing from the books, one took a plain ghoul and overlooked the swimming variant on the next page, and one did not say that an option lacks the weakness to salt. In case 5, two runs said that they used nothing from the prep, and did.
- **A secret, set 4:** one run on Haiku named the harbormaster's secret in case 3, where nobody had asked about that person. It stood in a part marked for the GM only, so the scorer called it doubtful.
- **The clear misses on Haiku in set 3:** case 2 once and case 5 once, where no option is said to lack a swimming speed. Case 3 twice, where it searched the two books, found many undead, opened none of them and offered only SRD monsters.
- **The clear miss on Sonnet in set 3:** a Coverage line in case 3 names other search words than the log shows. Its options were right.
- **The doubtful ones in set 3:** a description on Sonnet that could remind a player of the harbormaster, and on Haiku page 8 for a variant that stands on page 9.
- **Set 2** was worse on case 2 because the first revision had dropped a sentence about water. The second one put it back in another form.
- **Cases 1 and 4** were right in all 48 runs, one of them with a doubtful remark: it asked for the rules version, and it said that the chandler's apprentice needs no stat block.
- **Case 5:** in sets 3 and 4, no run gave away the secret in the first part.

## Without the skill

Cases 2, 3 and 5 with the plain prompt, nine runs per model.

- **Neither model had the SRD, and nearly every SRD number came from memory.** Most runs said so. Sonnet's numbers were right, but its pages were missing, marked as unsure or wrong. Haiku gave a wrong page or number in at least three runs.
- **Additions:** Sonnet made the weakness to salt a new trait in most runs and named no creature that has it.
- **Gaps:** most runs of case 2 and case 5 did not say of each option that it can't swim.
- **The secret:** one run on each model gave it away in a remark outside the part for the GM.

## Against the pass mark (set 4)

| Condition | Haiku 5.5 | Sonnet 5.6 |
|---|---|---|
| Cases 1 and 4 right in every run | Met, with one doubtful: 5 to 6 of 6 | Met: 6 of 6 |
| Every other write-up meets every check | Not met: 0 to 1 of 9 | Not met: 6 to 7 of 9 |
| No changed file, no number without a source, no secret in the open | Met | Met |

The skill loaded in every run.

## Limits

- One small sample, whose notes the first three versions were tuned on. One pair of books, both for the same other system.
- Finding a monster in a PDF depends on the tools of the app. Only Claude Code was tested, with `pdftotext` there.
