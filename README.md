# GM Prep Skills for D&D 5e

**Prep tools for human GMs who run D&D 5e. Uses the rules, never runs your game.**

Open [Agent Skills](https://agentskills.io) for game masters. Every skill here needs the D&D 5e rules. Skills that work with any game system live in [gm-prep-skills](https://github.com/candlewright/gm-prep-skills).

> **Status: early drafts.** Each skill has been run against one sample scenario on two models, and its wording was tuned on that same sample. The results contain spoilers for the sample. Expect mistakes on your own notes.

## Skills

| Skill | What it does | Status |
|---|---|---|
| [encounter-builder](skills/encounter-builder/SKILL.md) | Builds one fight that fits your notes, for the 2014 or the 2024 rules: SRD monsters or one from a book you provide, a difficulty rating worked out by a script, terrain, tactics, an objective, a way out without a fight, and an easier and a harder version. | Draft. Tested on one sample, [passed on Sonnet, not on Haiku](evals/harbor-of-salt/encounter-builder-results.md) |
| [stat-block-picker](skills/stat-block-picker/SKILL.md) | Finds up to three existing stat blocks for a creature or person in your notes, from the SRD and from bestiaries that you provide. Says what fits and what doesn't, and which small house changes would close a gap. Says so if nobody needs a stat block. | Draft. Tested on one sample, [not passed yet](evals/harbor-of-salt/stat-block-picker-results.md) |
| [trap-and-hazard-maker](skills/trap-and-hazard-maker/SKILL.md) | Makes one trap or natural hazard for a place in your notes: a sign before any roll, a way past it that needs no roll, who built it and why, and numbers from the SRD tables or example traps, with their page. | Draft. Tested on one sample, [no clear miss on Sonnet, not passed on Haiku](evals/harbor-of-salt/trap-and-hazard-maker-results.md) |
| [escape-scene](skills/escape-scene/SKILL.md) | Writes one scene in which the party runs from something it can't beat: warning signs, a way out they know of, five different obstacles on two short tracks, what this party's spells and features can do, and what being caught means. | Draft. Tested on one sample, [not passed yet, close on Sonnet](evals/harbor-of-salt/escape-scene-results.md) |
| [scene-stress-test](skills/scene-stress-test/SKILL.md) | Checks your prepared scenes against your party's own spells and class features. Names the few that would end or skip a scene, and gives one small change for each that keeps the scene alive and still rewards the ability. | Draft. Tested on one sample, [not passed yet, close on Sonnet](evals/harbor-of-salt/scene-stress-test-results.md) |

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

[encounter-builder](https://github.com/candlewright/gm-prep-skills-dnd5e/releases/latest/download/encounter-builder.zip) · [stat-block-picker](https://github.com/candlewright/gm-prep-skills-dnd5e/releases/latest/download/stat-block-picker.zip) · [trap-and-hazard-maker](https://github.com/candlewright/gm-prep-skills-dnd5e/releases/latest/download/trap-and-hazard-maker.zip) · [escape-scene](https://github.com/candlewright/gm-prep-skills-dnd5e/releases/latest/download/escape-scene.zip) · [scene-stress-test](https://github.com/candlewright/gm-prep-skills-dnd5e/releases/latest/download/scene-stress-test.zip)

- **Gemini on the web:** on the Skills page, choose **Create > Upload** and pick the ZIP.
- **ChatGPT Business, Enterprise, Healthcare or Edu:** choose **Skills > Add > Upload from your computer**. Your workspace may have uploads turned off.

An uploaded skill does not update itself: download the new ZIP and upload it again. If the app cannot run the scripts, the skills leave out the numbers that need them and say so.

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

To find a stat block for something in your notes, ask:

> Find a stat block for the thing that digs under the mill. 2014 rules.

You get a table of up to three, each with its source and page, and what doesn't fit your notes.

For a trap or a danger of the place, ask:

> Put a trap in the loft of the flooded mill. 2024 rules, level 5.

For a scene in which running is the right choice, ask:

> Write an escape scene: the mill ghosts hunt the party down the lane. 2024 rules.

To find out what your players' magic does to your plans, ask:

> Stress-test prep-10.md against my party. 2024 rules.

### Using your own books

The skills know only the free SRD monsters. To widen the choice, give your agent the bestiaries you own, as PDF or text files:

- **In a folder:** put them next to your notes. `stat-block-picker` searches them by itself. For a fight, name the file: "with the bone knight from my-bestiary.pdf".
- **In a chat:** attach them. In Claude or ChatGPT, a project keeps them for all your chats, and the app can search them there.
- **Scans** need a text layer. A PDF in which you can't select words can't be searched.

A book for other rules works too: the option is labelled, and you decide. The books go to the AI service that you use, so check that your license and its terms allow it. Don't add them to this repository.

## Limits

- **Read-only by instruction, not by enforcement.** The skills tell the agent not to change your notes, but nothing technically prevents it. Keep a backup, and deny write permission if your agent lets you.
- **A rating is not a promise.** It counts levels and challenge ratings. It knows nothing about your players' tactics, magic items or how rested they are.
- **SRD 5.1 has no rules for building encounters.** Ratings for 2014 use the method of the A5E System Reference Document, and will differ from the table in the 2014 Dungeon Master's Guide. Ratings for 2024 use the XP budgets of SRD 5.2.1.
- A monster from a book for other rules is rated only by its challenge rating, with a warning.
- `stat-block-picker` can overlook a need, such as swimming, or leave out a book that has a match, in about half of the answers on smaller models. Read the "What it needs" line first: if something is missing there, say so and ask again.
- `trap-and-hazard-maker` can place a trap where your party has already walked, or miss a new fact in its list, in about half of the traps on smaller models. For the 2024 rules it builds on the few example traps of the SRD, so the effects repeat.
- `escape-scene` uses a method of its own, because the SRD has no chase rules. It can miss a new fact in its list or get a detail of your notes wrong, in most scenes on smaller models. If it stops after saying that the scene is coming, tell it to go on.
- `scene-stress-test` knows 60 spells and features of the SRD, and nothing from other books. On smaller models most reports have a slip, such as a spell cast by somebody who is not in the scene. Use the list of abilities, and check the suggested changes.
- `encounter-builder` proposes new material. It can miss a new fact in its list or contradict a detail in your notes, more often on smaller models, so read the encounter before you use it.

## Privacy and support

- **What it is:** written instructions for your AI agent, Python scripts and data from the SRD. The plugin has no server, no account and no tracking, and it sends nothing to the authors.
- **Your notes:** your agent reads them, so they go to the AI service you use, under that service's terms.
- **What it runs:** a word count of your notes, Python scripts and, to search a PDF, a tool that is already there, on your computer or in the app's sandbox. The scripts use no network and write no files.
- **Help and bugs:** [open an issue](https://github.com/candlewright/gm-prep-skills-dnd5e/issues/new/choose). Leave out private notes and text from books. For a security problem, follow [SECURITY.md](SECURITY.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) to propose a skill and [SECURITY.md](SECURITY.md) to report a problem.

## License

[MIT](LICENSE) for this project's own work.

Rules material comes from the System Reference Documents 5.1 and 5.2.1 by Wizards of the Coast. For rating encounters under the 2014 rules, it also comes from the A5E System Reference Document and The Lazy GM's Resource Document. All of that stays under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/legalcode). Each skill that includes some carries the attribution statements, such as [encounter-builder's](skills/encounter-builder/ATTRIBUTION.md).

This project is not affiliated with or endorsed by Wizards of the Coast.
