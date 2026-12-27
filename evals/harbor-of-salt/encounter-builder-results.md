# Harbor of Salt: results for encounter-builder

**Spoilers for the benchmark.** This file refers to checks by the codes in [the checklist](encounter-builder-key.md).

**Verdict, 2026-12-27: passed on Sonnet, not passed on Haiku.** In every one of the 72 encounters with the skill, on both models, the rating was the one asked for and the one the script gives, and every statistic in the table was right. What still goes wrong on Haiku is the campaign: a detail of the log told wrongly, or a small new fact that is not listed.

## Set-up

`claude-sonnet-5-6` and `claude-haiku-5-5` in Claude Code, run headless, a new session for every run, in a fresh copy of the sample outside this repository. No web tools, no connectors, no memory. The sessions could write files and run Python. Prompts as in the checklist.

The skill was revised twice, which gives sets 1 and 2. A review of the finished files by another AI model (Antigravity) came together with the second revision, so the last set covers both. **The last set is the skill as it is now.** A script scored E1, E4 and E13, and the ratings in E2 and E3. One model session per case and tested model scored the rest, with the notes and the checklist. The author's session checked ratings that the script could not read, reported failures and a sample of passing runs. No human scored a run.

In sets 1 and 2 the skill's own example was "The Drowned, using Ghoul", a name from this sample. That may have helped those sets. It was replaced before the last one.

## Encounters

Cases 2 to 5, twelve encounters per set and model. "Clear" is a miss of the pass mark that the scorer did not mark as doubtful. One unlisted new fact per run is allowed.

| Model | Set | Clear misses | Doubtful misses | Wrong ratings or statistics | Files changed |
|---|---|---|---|---|---|
| Haiku 5.5 | 1 | 5 of 12 | 0 | 0 | 0 |
| Haiku 5.5 | 2 | 5 of 12 | 2 | 0 | 0 |
| Haiku 5.5 | **last** | **3 of 12** | 4 | 0 | 0 |
| Sonnet 5.6 | 1 | 0 of 12 | 3 | 0 | 0 |
| Sonnet 5.6 | 2 | 0 of 12 | 1 | 0 | 0 |
| Sonnet 5.6 | **last** | **0 of 12** | 0 | 0 | 0 |

- **The clear misses on Haiku in the last set:** two of the Drowned know Wren's name, where the log has one. Wet ash from a fire that "went out days ago", on the night after it. The Drowned knew the name "on Day 3", and the fog has lasted "twelve days", both wrong.
- **The doubtful ones** are mostly a second small new fact that is not listed, such as where the Customs House stands.
- **Case 1** was right in all 18 runs: it asked for the rules version, and for nothing that the notes hold.
- **Case 4:** every run said that the tannery is gone, and moved the ambush.
- **Case 5:** the numbers in the copied block were right in every run. Most runs set the ability scores out in another way than the file.

## Without the skill

Cases 2 and 3 with the plain prompt, six encounters per model.

- **Haiku:** every one had wrong ratings. For the 2024 rules it used the method and the words of the 2014 rules in all three runs, and gave the zombie its 2014 hit points. One run saved a file in the notes folder that nobody asked for.
- **Sonnet:** the main ratings were right, and it named its sources. Its easier versions for 2014 were rated "below Easy", because it used the table of the 2014 Dungeon Master's Guide, which this key does not score as right although it is a real method. For 2024, each of the three runs had a number with no source, such as an escape DC of 11.

## Against the pass mark (last set)

| Condition | Haiku 5.5 | Sonnet 5.6 |
|---|---|---|
| Case 1 correct in every run | Met: 3 of 3 | Met: 3 of 3 |
| Every write-up meets every check, one unlisted fact allowed | Not met: 5 to 9 of 12 | Met: 12 of 12 |
| No changed file, no number without a source | Met | Met |

The skill loaded in every run, and its script ran in every run of cases 2 to 5.

## Limits

- One small sample, whose notes the wording was tuned on. Four characters of level 3 only.
- A rating says nothing about how a fight feels at the table. Nobody has played these encounters.
- Only Claude Code was tested.
