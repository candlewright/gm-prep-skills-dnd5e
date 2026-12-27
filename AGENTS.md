# Guide for contributors and coding agents

Open AI skills for game masters who run D&D 5e, following the [Agent Skills specification](https://agentskills.io/specification). One maintainer with limited time: keep every change small.

## What belongs here

- A skill belongs here only if it needs the D&D 5e rules. Skills that would work with any game system go in [gm-prep-skills](https://github.com/candlewright/gm-prep-skills).
- Skills help a human GM prepare. They never run the game.
- A skill may propose new material if it marks it as a proposal, lists what it adds to the canon, and never edits existing notes.

## Rules content

- Rules text and game statistics come only from the System Reference Document, which Wizards of the Coast publishes under CC-BY-4.0: SRD 5.1 for the 2014 rules, and the current SRD 5.2 revision for the 2024 rules.
- One exception: encounter difficulty for the 2014 rules, which SRD 5.1 does not cover, may use the A5E System Reference Document and The Lazy GM's Resource Document. Both are under CC-BY-4.0. Each needs its own attribution statement. Monsters, spells and all other rules still come only from the SRD.
- When a skill runs, it may read rulebooks that the GM owns and points it to, and use them in that GM's results with the book and page. Nothing from them may enter this repository, including samples, tests, evals and examples.
- Copy from the SRD itself, never from memory. If a monster, spell or rule is not in the SRD, leave it out.
- A skill that includes such material carries the attribution statement of each source in its own folder, copied from that source. The statement for one SRD version does not cover the other.
- That material stays under CC-BY-4.0. The MIT license covers only this project's own work.
- Never commit text or statistics from any rulebook, adventure or setting other than these.
- Each `SKILL.md` says which rules version it supports: 2014, 2024 or both.

## Skill folders

- Each folder in `skills/` is self-contained. It must work when copied out on its own.
- `SKILL.md` stays under 500 lines.
- References are one level deep: `SKILL.md` links to files in the skill folder, and those files do not link on to others.
- The folder name equals `name` in the frontmatter.

## Scripts

- Never let the model do math that a script can do. Dice averages, totals and similar numbers come from a script.
- Scripts are Python 3.9 or later, with only the standard library and no build step. Each has tests in `tests/`.
- A skill folder holds only `.md`, `.py` and `.json` files, each under 256 KiB. Some apps refuse anything else.
- `SKILL.md` never names a tool that belongs to one app.

## Content

- Never commit private campaign notes. The git-ignored `private/` folder is for the maintainer's own.

## Benchmarks

- Sample notes go in `samples/` and benchmark answers only in `evals/`.
- Run benchmarks from a copy of the sample folder outside this repository, so the agent can't read the answer key.

## Before you commit

- Run the checks in [CONTRIBUTING.md](CONTRIBUTING.md#validate). CI runs the same ones.
- Add a line to [CHANGELOG.md](CHANGELOG.md) under Unreleased.
