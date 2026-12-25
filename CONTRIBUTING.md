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
```

The first check is the [Agent Skills](https://agentskills.io/specification) reference validator. It has nothing to validate until the first skill exists. The second checks that relative links in Markdown files point to files that exist.

## Your content

By opening a pull request you confirm that you wrote the content or otherwise have the right to submit it, and that you license it under the [MIT License](LICENSE).

The one exception is material from the System Reference Document (SRD). It stays under CC-BY-4.0, and the skill that uses it must carry the attribution statement copied from that SRD. See [AGENTS.md](AGENTS.md#rules-content).

Don't include text or statistics from any other rulebook, adventure or setting, or anyone's private campaign notes.
