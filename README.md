# GM Prep Skills for D&D 5e

**Prep tools for human GMs who run D&D 5e. Uses the rules, never runs your game.**

Open [Agent Skills](https://agentskills.io) for game masters. Every skill here needs the D&D 5e rules. Skills that work with any game system live in [gm-prep-skills](https://github.com/candlewright/gm-prep-skills).

> **Status: early drafts.** Each skill has been run against one sample scenario on two models, and its wording was tuned on that same sample. The results contain spoilers for the sample. Expect mistakes on your own notes.

## Skills

| Skill | What it does | Status |
|---|---|---|
| [encounter-builder](skills/encounter-builder/SKILL.md) | Builds one fight that fits your notes, for the 2014 or the 2024 rules: SRD monsters or one from a book you provide, a difficulty rating worked out by a script, terrain, tactics, an objective, a way out without a fight, and an easier and a harder version. | Draft. Tested on one sample, [passed on Sonnet, not on Haiku](evals/harbor-of-salt/encounter-builder-results.md) |

## Install

### Claude on the web, desktop or mobile

1. In Claude, open **Plugins** in the sidebar, or **Customize > Plugins**.
2. Choose **Add > Add marketplace** and enter `candlewright/gm-prep-skills-dnd5e`.
3. Add the **gm-prep-skills-dnd5e** plugin.
4. Start a chat, attach your notes and ask for what you need, as under [Use](#use).

The skills run a Python script, so **code execution and file creation** must be on under **Settings > Capabilities**. On a work or school account, an admin may have to allow plugins.

### Claude Code

```
/plugin install gm-prep-skills-dnd5e --marketplace candlewright/gm-prep-skills-dnd5e
```

You need [Python](https://www.python.org/downloads/) 3.9 or later.

### Gemini and ChatGPT

These take one skill at a time, as a ZIP file. Download the ones you want:

[encounter-builder](https://github.com/candlewright/gm-prep-skills-dnd5e/releases/latest/download/encounter-builder.zip)

- **Gemini on the web:** on the Skills page, choose **Create > Upload** and pick the ZIP.
- **ChatGPT Business, Enterprise, Healthcare or Edu:** choose **Skills > Add > Upload from your computer**. Your workspace may have uploads turned off.

An uploaded skill does not update itself: download the new ZIP and upload it again. If the app cannot run the script, the skill gives you no rating and says so.

### Codex

```sh
codex plugin marketplace add candlewright/gm-prep-skills-dnd5e
codex plugin add gm-prep-skills-dnd5e@candlewright-dnd5e
```

### Cursor, Gemini CLI and other agents

```sh
npx skills add candlewright/gm-prep-skills-dnd5e
```

The command comes from the [skills CLI](https://github.com/vercel-labs/skills).

### Where it was tried

The benchmarks were run in Claude Code. Nobody has tested these skills in the other apps yet, so [tell us](https://github.com/candlewright/gm-prep-skills-dnd5e/issues/new/choose) how it goes.

## Use

Open your agent in your notes folder, or attach your notes to a chat, and ask:

> Build a fight at the toll gate for four level 2 characters. 2014 rules.

Say which rules you use, 2014 or 2024. If your notes don't give the party's levels, say those too. You get a proposal that starts like this:

```markdown
# The last sack of flour (proposal)

**Rules:** 2014 · **Party:** 4 characters, levels 2, 2, 2 and 3 · **Difficulty:** Easy
**Situation:** The millers' league can't pay its carters since the flood took the boats. Five of them have barred the gate and are loading the mill's last flour onto a handcart.

| Creature | Count | Stat block | CR | AC | HP |
|---|---|---|---|---|---|
| Unpaid carter | 4 | Bandit (SRD 5.1, p. 396) | 1/8 | 12 | 11 |
| Hob, the lead carter | 1 | Thug (SRD 5.1, p. 402) | 1/2 | 11 | 32 |
```

To use a monster from a book you own, put the file in the folder and name it: "with the bone knight from my-bestiary.pdf".

## Limits

- **Read-only by instruction, not by enforcement.** The skills tell the agent not to change your notes, but nothing technically prevents it. Keep a backup, and deny write permission if your agent lets you.
- **A rating is not a promise.** It counts levels and challenge ratings. It knows nothing about your players' tactics, magic items or how rested they are.
- **SRD 5.1 has no rules for building encounters.** Ratings for 2014 use the method of the A5E System Reference Document, and will differ from the table in the 2014 Dungeon Master's Guide. Ratings for 2024 use the XP budgets of SRD 5.2.1.
- A monster from a book for other rules is rated only by its challenge rating, with a warning.
- `encounter-builder` proposes new material. It can miss a new fact in its list or contradict a detail in your notes, more often on smaller models, so read the encounter before you use it.

## Privacy and support

- **What it is:** written instructions for your AI agent, a Python script and monster data from the SRD. The plugin has no server, no account and no tracking, and it sends nothing to the authors.
- **Your notes:** your agent reads them, so they go to the AI service you use, under that service's terms.
- **What it runs:** a word count of your notes, and a Python script, on your computer or in the app's sandbox. The script uses no network and writes no files.
- **Help and bugs:** [open an issue](https://github.com/candlewright/gm-prep-skills-dnd5e/issues/new/choose). Leave out private notes and text from books. For a security problem, follow [SECURITY.md](SECURITY.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) to propose a skill and [SECURITY.md](SECURITY.md) to report a problem.

## License

[MIT](LICENSE) for this project's own work.

Rules material comes from the System Reference Documents 5.1 and 5.2.1 by Wizards of the Coast. For rating encounters under the 2014 rules, it also comes from the A5E System Reference Document and The Lazy GM's Resource Document. All of that stays under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/legalcode). Each skill that includes some carries the attribution statements, such as [encounter-builder's](skills/encounter-builder/ATTRIBUTION.md).

This project is not affiliated with or endorsed by Wizards of the Coast.
