# Contributing

This project has one maintainer with limited time. Small, focused changes are the ones that get merged.

## Propose a skill

1. Open a skill proposal before you write anything: <https://github.com/candlewright/gm-prep-skills-dnd5e/issues/new/choose>. Describe the real problem at your table and which D&D 5e rules the skill needs.
2. Wait for a reply. A skill belongs here only if it needs the D&D 5e rules. A skill that would work with any game system belongs in [gm-prep-skills](https://github.com/candlewright/gm-prep-skills).
3. Open a pull request that follows [AGENTS.md](AGENTS.md).

Every change to `main` goes through a pull request that passes CI and is approved by a member of the admins team. Nobody can approve their own pull request.

## Validate

You need Python 3.11 or later and Node.js 20 or later. On Windows, run the loop in Git Bash.

```sh
pip install skills-ref==0.1.1
for dir in skills/*/; do [ -d "$dir" ] || continue; agentskills validate "${dir%/}"; done
node scripts/check-links.mjs
python -m unittest discover -s tests
python -m unittest discover -s tools/srd
python tools/sync_shared.py --check
```

The first check is the [Agent Skills](https://agentskills.io/specification) reference validator. The second checks that relative links in Markdown files point to files that exist. The next two test the scripts, the monster data and the packaging. The last one checks that the files which skills share are identical. CI runs them on Python 3.9 as well.

## Monster data

The files in `skills/encounter-builder/data/` are extracted from the official SRD PDFs. Don't edit them by hand. To make them again you need `pdftotext`, and a work folder outside this repository:

```sh
python tools/srd/extract.py ../srd-work
```

It downloads the PDFs, checks that they are the pinned versions, and writes nothing if any monster lacks a field. After that, `python tools/srd/extract_traps.py ../srd-work` makes the data for `trap-and-hazard-maker` from the same folder, and `python tools/srd/extract_tools.py ../srd-work` the lists of spells and class features that the tests compare with. A misprint in a PDF goes into `tools/srd/corrections.json` with its page and reason.

## Shared files

Every skill has to work on its own, so skills that need the same script or data each have a copy. The original is in `skills/encounter-builder/`. Change it there, and run `python tools/sync_shared.py`, which updates the copies.

## Release

Publish a GitHub release from `main` with a tag such as `v0.1.0`, after moving the Unreleased lines in [CHANGELOG.md](CHANGELOG.md) under that version. The Release workflow then attaches one ZIP per skill. The download links in the README always point to the newest release.

## Your content

By opening a pull request you confirm that you wrote the content or otherwise have the right to submit it, and that you license it under the [MIT License](LICENSE).

The one exception is material from the System Reference Document (SRD). It stays under CC-BY-4.0, and the skill that uses it must carry the attribution statement copied from that SRD. For the difficulty of 2014 encounters, the same holds for the A5E System Reference Document and The Lazy GM's Resource Document. See [AGENTS.md](AGENTS.md#rules-content).

Don't include text or statistics from any other rulebook, adventure or setting, or anyone's private campaign notes.
