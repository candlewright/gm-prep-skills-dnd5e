# Changelog

Notable changes to this project. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## 0.1.1 - 2026-12-27

No new skills. `encounter-builder` lost hints on the sample campaign and got two stricter checks.

### Changed

- `encounter-builder`: instructions that described situations of the Harbor of Salt sample were made general, and its benchmark was run again. Sonnet still passes. Haiku did slightly worse than before.
- `encounter-builder`: the check for secrets now covers what the creatures show or say, and the check for numbers covers numbers in explanations.

## 0.1.0 - 2026-12-27

First release. All five skills are early drafts, and none has passed its own benchmark on both tested models yet.

### Added

- `encounter-builder` skill: builds one fight that fits the GM's notes, for the 2014 or the 2024 rules, with a script that rates the difficulty and SRD monster data for both versions.
- `stat-block-picker` skill: finds up to three existing stat blocks for something in the GM's notes, from the SRD and the GM's own books, and says what doesn't fit.
- `trap-and-hazard-maker` skill: makes one trap or natural hazard that fits the notes, with a sign, a way past it without a roll, and numbers from the SRD.
- `escape-scene` skill: writes a scene in which the party flees from something it can't beat, with obstacles, two tracks and the uses of the party's own spells and features.
- `scene-stress-test` skill: names the spells and class features of the party that would end or skip a prepared scene, with a small change for each.
- Python tests for the scripts, the monster data and the packaging, on Linux and Windows.
- Packaging as a Claude and Codex plugin, and a workflow that attaches a ZIP of each skill to a release.
- Repository docs, issue forms, and CI that validates skills and checks Markdown links.
