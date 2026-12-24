# Encounter Builder Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **Gate:** do not start Task 1 until Antigravity has reviewed this plan and the spec, and the real findings are fixed. That is possible from 27 December 2026.

**Goal:** Ship the `encounter-builder` skill: it reads a GM's notes and proposes one D&D 5e encounter, rated by a script, for the 2014 or the 2024 rules.

**Architecture:** Pure TypeScript modules (dice, challenge ratings, difficulty) sit under a thin command line, bundled to one `.mjs`. A separate maintainer tool extracts monsters from the official PDFs into two committed JSON files. `SKILL.md` tells the model how to read the notes and when to call the script.

**Tech Stack:** TypeScript on Node 24 (run directly, `node:test`), esbuild, `pdftotext` for the extractor only.

**Spec:** [2026-12-24-encounter-builder-design.md](../specs/2026-12-24-encounter-builder-design.md)

## Global Constraints

- The shipped script runs on Node.js 20 or later with no runtime dependencies. Development uses Node 24.
- Development dependencies are only `esbuild`, `typescript` and `@types/node`, with exact versions.
- `skills/encounter-builder/` works when copied out on its own. `SKILL.md` is under 500 lines; references are one level deep.
- Monsters and rules come only from SRD 5.1 and SRD 5.2.1. The 2014 difficulty method comes from the A5E SRD and The Lazy GM's Resource Document. Copy from the sources, never from memory.
- `5e-bits/5e-database` is for comparison only. Nothing is copied from it.
- The two rules versions are never combined. `--rules` has no default.
- The skill may read rulebooks the GM points to when it runs. Nothing from them enters the repository, including tests and examples.
- Never describe an encounter as balanced.
- PDFs, downloads and benchmark runs stay outside the repository.
- Every commit ends with the `Co-Authored-By` line in force for the session. Never push to `main`.

## Review Focus

1. **SRD 5.1 names with a comma,** such as "Elf, Drow": `--monsters` must not split them. (Task 4)
2. **Plurals,** such as "2 Ghouls": an error that suggests "Ghoul", never a silent match or a crash. (Task 4)
3. **A skill folder whose path has spaces,** common on Windows: the data files still load. (Task 4)
4. **A party on both sides of level 5,** such as 4,4,5,5: the average, 4.5, decides the low-level rules. (Task 2)
5. **Creatures worth 0 XP at CR 0:** their printed 0 XP is used, not the table's 10, and their CR still steps up for a low-level party. (Tasks 2 and 3)

## File Structure

```text
package.json, package-lock.json, tsconfig.json
src/encounter-builder/
  dice.ts          averages of dice expressions
  challenge.ts     CR parsing, CR-to-XP table
  difficulty.ts    budgets and ratings for both versions
  monsters.ts      Monster type, loading, lookup, search
  cli.ts           parses arguments, formats text
  main.ts          entry point for the bundle
  *.test.ts        next to each module
tools/srd/
  extract.ts       downloads, checks hashes, writes the JSON
  parse-2014.ts, parse-2024.ts
  corrections.json
```

---

### Task 1: Tooling and dice

**Files:**
- Create: `package.json`, `package-lock.json`, `tsconfig.json`, `src/encounter-builder/dice.ts`, `src/encounter-builder/dice.test.ts`
- Modify: `.github/workflows/ci.yml`, `.github/dependabot.yml`

**Interfaces:**
- Produces: `interface DiceRange { min: number; average: number; max: number }` and `rollRange(expression: string): DiceRange`. `average` is exact, such as 6.5. Also `srdAverage(expression: string): number`, rounded down with a minimum of 1, as the SRDs print it. Both throw `Error` with a one-line message on bad input.

- [ ] **Step 1: Set up the package.** `private: true`, `type: module`, `engines.node: ">=24"`, no `dependencies`. Install the three development dependencies with `npm install --save-exact --save-dev`. Scripts:
  - `test`: `node --test "src/**/*.test.ts" "tools/**/*.test.ts"`
  - `typecheck`: `tsc --noEmit`

  In `tsconfig.json`: `strict`, `noEmit`, `module` and `moduleResolution` `nodenext`, `allowImportingTsExtensions`, `erasableSyntaxOnly`, `types: ["node"]`. Imports use the `.ts` extension.

- [ ] **Step 2: Write the failing tests**

```ts
test('range', () => {
  assert.deepEqual(rollRange('2d6+3'), { min: 5, average: 10, max: 15 });
  assert.deepEqual(rollRange('1d12'), { min: 1, average: 6.5, max: 12 });
  assert.deepEqual(rollRange('5d8 + 1d6 - 2'), { min: 4, average: 24, max: 44 });
  assert.deepEqual(rollRange('1d4 \u2212 1'), { min: 0, average: 1.5, max: 3 });
});
test('SRD averages round down, minimum 1', () => {
  assert.equal(srdAverage('5d8'), 22);
  assert.equal(srdAverage('1d4-3'), 1);
});
test('bad input', () => {
  for (const bad of ['', 'd', '2d', '2x6', '0d6', '2d0', '2d6+']) assert.throws(() => rollRange(bad));
});
```

- [ ] **Step 3:** Run `npm test`. Expected: FAIL, `dice.ts` not found.
- [ ] **Step 4: Implement `dice.ts`.** `d6` without a count means `1d6`.
- [ ] **Step 5:** Run `npm test && npm run typecheck`. Expected: all pass, no type errors.
- [ ] **Step 6: Extend CI.** Add `actions/setup-node` with Node 24, pinned to a commit SHA with the version in a comment like the other actions, then `npm ci`, `npm run typecheck` and `npm test`. Dependabot: add the `npm` ecosystem for `/`, monthly.
- [ ] **Step 7:** Commit: `Add TypeScript tooling and dice averages`.

---

### Task 2: Difficulty for both versions

**Files:**
- Create: `challenge.ts`, `difficulty.ts` and their tests in `src/encounter-builder/`

**Interfaces:**
- Produces, `challenge.ts`:
  - `crEighths(cr: string): number`: `'1/8'` → 1, `'1/4'` → 2, `'1/2'` → 4, `'3'` → 24. Throws unless the CR is one the SRD has: 0, 1/8, 1/4, 1/2, 1 to 30.
  - `XP_BY_CR: Record<string, number>`: the SRD's "Experience Points by Challenge Rating" table, with CR 0 as 10.
- Produces, `difficulty.ts`:

```ts
export interface Entry { name: string; count: number; cr: string; xp: number; hp: number | null; block: string }
export type Rating2024 = 'Low' | 'Moderate' | 'High' | 'Above High';
export type Rating2014 = 'Below Easy' | 'Easy' | 'Medium' | 'Hard' | 'Deadly' | 'Impossible';
export function budget2024(party: number[]): { low: number; moderate: number; high: number };
export function rate2024(party: number[], entries: Entry[]): { rating: Rating2024; xp: number; notes: string[] };
export function rate2014(party: number[], entries: Entry[]): { rating: Rating2014; encounterCr: number; totalLevel: number; warning: string | null };
export function checkParty(party: number[]): void; // throws: 1 to 10 whole levels, each 1 to 20
```

`block` is the stat block used, for counting different blocks. `entry.xp` is the XP of one creature, already the lair value where that applies. `encounterCr` includes the low-level step.

- [ ] **Step 1: Write the failing tests.** `n(count, cr, xp?)` is a test helper that builds an `Entry`, with XP from `XP_BY_CR` unless given.

```ts
const four = (level: number) => [level, level, level, level];

test('2024: SRD worked examples', () => {
  assert.equal(budget2024(four(1)).low, 200);
  assert.equal(budget2024([3, 3, 3, 3, 3]).moderate, 1125);
  assert.equal(budget2024(Array(6).fill(15)).high, 46800);
  assert.equal(rate2024([3, 3, 3, 3, 3], [n(2, '2'), n(9, '1/8')]).rating, 'Moderate'); // exactly 1,125
});
test('2024: budgets are ceilings', () => {
  assert.equal(rate2024(four(1), [n(8, '1/8')]).rating, 'Low');         // 200 of 200
  assert.equal(rate2024(four(1), [n(9, '1/8')]).rating, 'Moderate');    // 225
  assert.equal(rate2024(four(1), [n(16, '1/8')]).rating, 'High');       // 400 of 400
  assert.equal(rate2024(four(1), [n(17, '1/8')]).rating, 'Above High'); // 425
});
test('2024: mixed levels add up per character', () => {
  assert.deepEqual(budget2024([3, 3, 3, 4]), { low: 700, moderate: 1050, high: 1700 });
});
test('2024: notes', () => {
  assert.equal(rate2024(four(4), [n(8, '1/4')]).notes.length, 0);
  assert.match(rate2024(four(4), [n(9, '1/4')]).notes.join(), /two creatures per character/);
  assert.match(rate2024(four(4), [n(1, '5')]).notes.join(), /higher than the party's level/);
  assert.match(rate2024(four(4), [n(1, '1/8'), n(1, '1/4'), n(1, '1/2'), n(1, '1')]).notes.join(), /stat blocks/);
});
test('2014: cutoffs, total level 12 above the low-level rules', () => {
  const cases: [Entry[], Rating2014][] = [
    [[n(1, '1/2'), n(1, '1/4'), n(1, '1/8')], 'Below Easy'],
    [[n(1, '1')], 'Easy'], [[n(2, '1'), n(7, '1/8')], 'Easy'],
    [[n(1, '3')], 'Medium'], [[n(4, '1'), n(7, '1/8')], 'Medium'],
    [[n(1, '5')], 'Hard'], [[n(6, '1'), n(7, '1/8')], 'Hard'],
    [[n(1, '7')], 'Deadly'], [[n(11, '1'), n(7, '1/8')], 'Deadly'],
    [[n(1, '12')], 'Impossible'],
  ];
  for (const [entries, rating] of cases) assert.equal(rate2014([12], entries).rating, rating);
});
test('2014: A5E goblin example, and small CRs step up', () => {
  const r = rate2014([1, 1, 1], [n(2, '1/4')]);
  assert.deepEqual([r.rating, r.encounterCr, r.warning], ['Medium', 1, null]);
  assert.equal(rate2014(four(1), [n(8, '0', 0)]).encounterCr, 1);
  assert.equal(rate2014(four(5), [n(2, '1/4')]).encounterCr, 0.5);
});
test('2014: a single monster above 1.5 times the average level is Impossible', () => {
  assert.equal(rate2014(four(4), [n(1, '6')]).rating, 'Medium');
  assert.equal(rate2014(four(4), [n(1, '7')]).rating, 'Impossible');
});
test('2014: low-level warning', () => {
  assert.equal(rate2014(four(3), [n(3, '1')]).warning, null);              // 3 is not more than 3
  assert.match(rate2014(four(3), [n(4, '1')]).warning!, /might be deadly/);
  assert.match(rate2014(four(1), [n(1, '1')]).warning!, /might be deadly/); // single maximum is 0.5
  assert.equal(rate2014(four(5), [n(4, '5')]).warning, null);
});
test('a party around level 5 uses the average', () => {
  assert.equal(rate2014([4, 4, 5, 5], [n(4, '1/2')]).encounterCr, 4); // 4.5: low-level rules
  assert.equal(rate2014([4, 5, 5, 6], [n(4, '1/2')]).encounterCr, 2); // 5: not
});
test('the same fight in both versions', () => {
  assert.equal(rate2014(four(4), [n(1, '5')]).rating, 'Medium');
  assert.match(rate2014(four(4), [n(1, '5')]).warning!, /might be deadly/);
  assert.equal(rate2024(four(4), [n(1, '5')]).rating, 'High');
});
test('party limits', () => {
  for (const bad of [[], [0], [21], [2.5], Array(11).fill(1)]) assert.throws(() => checkParty(bad));
});
```

- [ ] **Step 2:** Run `npm test`. Expected: FAIL, modules not found.
- [ ] **Step 3: Implement.** Compare whole numbers, in eighths of a CR and cross-multiplied; never compare rounded decimals. XP Budget per Character, SRD 5.2.1 p. 202 (Low/Moderate/High). Check each row against the PDF page, not only against this list:

  1: 50/75/100 · 2: 100/150/200 · 3: 150/225/400 · 4: 250/375/500 · 5: 500/750/1,100 · 6: 600/1,000/1,400 · 7: 750/1,300/1,700 · 8: 1,000/1,700/2,100 · 9: 1,300/2,000/2,600 · 10: 1,600/2,300/3,100 · 11: 1,900/2,900/4,100 · 12: 2,200/3,700/4,700 · 13: 2,600/4,200/5,400 · 14: 2,900/4,900/6,200 · 15: 3,300/5,400/7,800 · 16: 3,800/6,100/9,800 · 17: 4,500/7,200/11,700 · 18: 5,000/8,700/14,200 · 19: 5,500/10,700/17,200 · 20: 6,400/13,200/22,000

- [ ] **Step 4:** Run `npm test && npm run typecheck`. Expected: all pass.
- [ ] **Step 5:** Commit: `Rate encounters for the 2014 and 2024 rules`.

---

### Task 3: Monster data

**Files:**
- Create: `src/encounter-builder/monsters.ts`, `monsters.test.ts`, `data.test.ts`, the four files in `tools/srd/`, `tools/srd/parse.test.ts`, `skills/encounter-builder/data/monsters-2014.json`, `skills/encounter-builder/data/monsters-2024.json`

**Interfaces:**
- Consumes: `srdAverage`, `crEighths`, `XP_BY_CR`.
- Produces:

```ts
export type Rules = '2014' | '2024';
export interface Monster {
  name: string; size: string; type: string; cr: string; xp: number; lairXp?: number;
  ac: number; hp: number; hpFormula: string; page: number; text: string;
}
export function loadMonsters(rules: Rules, dataDir: string): Monster[];
export function findByName(monsters: Monster[], name: string): Monster; // ignores case; throws, listing up to 3 closest names
export function search(monsters: Monster[], q: { crMin?: string; crMax?: string; type?: string; size?: string; text?: string }): Monster[]; // by CR, then name
```

- [ ] **Step 1: Write the data tests,** run for both files:
  - 317 monsters for 2014 and 330 for 2024, with unique names, sorted by name.
  - Every field is present and not empty; `page` is within the PDF's page count.
  - Every `N (XdY ± Z)` in `text`, and `hp` with `hpFormula`, satisfies `srdAverage`.
  - `xp` equals `XP_BY_CR[cr]`. Two exceptions: CR 0 may be 0 or 10, and the 2024 Archmage is 8,000.
  - 27 monsters in 2024 have `lairXp`, each more than `xp`. None in 2014 has it.
  - `text` has no page footer ("System Reference Document"), and no other monster's name line followed by a size and type line.
  - Spot values: the Ghoul has CR 1, 200 XP, AC 12 and 22 (5d8) hit points in both. The 2024 Adult Red Dragon has 18,000 XP, and the 2024 Fire Giant 5,000.
- [ ] **Step 2: Write the lookup tests** against a small list made in the test: case is ignored; "Ghouls" throws and the message contains "Ghoul"; `search` with a CR range from 1/4 to 3 includes both ends; `text` matches inside the stat block.
- [ ] **Step 3:** Run `npm test`. Expected: FAIL, no data and no module.
- [ ] **Step 4: Implement `monsters.ts`.** Closest names by edit distance.
- [ ] **Step 5: Implement the extractor.** `node tools/srd/extract.ts <work-folder>` downloads both PDFs to the work folder, stops if a SHA-256 differs from the spec, runs `pdftotext` without `-layout`, parses, applies `corrections.json`, and writes the JSON. It lists every block with a missing field and then exits with code 1, writing nothing. What a trial extraction showed:
  - Text is split by form feeds into pages. Take the page number from the printed footer.
  - 5.1: turn `\r` into a space before splitting into lines, or every word becomes a line. A block starts at a line that opens with a size and has "Armor Class" within four lines; the name is the line before.
  - 5.2.1: a block starts at a line with a size, a type and an alignment. The name is the line before, often printed twice. Fields come out of order, so find each by its label.
  - Not monsters: Avatar of Death and Giant Fly in both; Animated Object, Draconic Spirit, Giant Insect and Otherworldly Steed in 5.2.1.
  - Group headings such as "Giants" sit between blocks and belong to neither.

  `corrections.json` maps a version and name to replaced fields, each with its PDF page and a reason.
- [ ] **Step 6: Parser tests** with short fixtures from the PDFs: a plain block, a 5.1 block that crosses a page, a 5.2.1 block with fields out of order, and one with a lair value.
- [ ] **Step 7:** Run the extractor with a work folder outside the repository, then `npm test`. Expected: all pass. If a count differs from 317 or 330, compare name by name with the PDF, and correct the parser, or the spec and the test. Never change a number only to pass.
- [ ] **Step 8: Compare names** with `5e-bits/5e-database` (`src/2014/en/` and `src/2024/en/`, `5e-SRD-Monsters.json`), from the work folder. Explain every difference in the commit message.
- [ ] **Step 9: Check by eye.** Compare ten blocks per version with the rendered PDF pages, word by word, including the longest and one that crosses a page. List the names in the commit message.
- [ ] **Step 10:** Commit: `Add SRD monster data and its extractor`.

---

### Task 4: Command line and bundle

**Files:**
- Create: `src/encounter-builder/cli.ts`, `cli.test.ts`, `main.ts`, `skills/encounter-builder/scripts/encounter.mjs` (built)
- Modify: `package.json`, `.github/workflows/ci.yml`

**Interfaces:**
- Consumes: everything produced by Tasks 1 to 3.
- Produces: `run(args: string[], dataDir: string): { code: 0 | 1; out: string; err: string }`. `main.ts` prints the result, sets the exit code, and passes `fileURLToPath(new URL('../data/', import.meta.url))`.

- [ ] **Step 1: Write the failing tests.** `ok(...args)` asserts code 0 and returns `out`. `fails(...args)` asserts code 1, an empty `out` and a single line in `err`, and returns `err`.

```ts
const p3 = ['--party', '3,3,3,3'];
test('rate 2014', () => {
  const out = ok('rate', '--rules', '2014', ...p3, '--monsters', '4 Ghoul');
  for (const line of [/A5E SRD method; SRD 5\.1 has no encounter-building rules/, /Rating: Medium/,
    /might be deadly/, /Encounter CR: 4\b/, /Total XP: 800/, /Total hit points: 88/]) assert.match(out, line);
});
test('rate 2024', () => {
  const out = ok('rate', '--rules', '2024', ...p3, '--monsters', '4 Ghoul');
  for (const line of [/Rating: Moderate/, /Total XP: 800/, /100 XP unspent/]) assert.match(out, line);
  assert.doesNotMatch(out, /A5E|deadly/);
});
test('budget', () => {
  assert.match(ok('budget', '--rules', '2024', ...p3), /Low.*600[\s\S]*Moderate.*900[\s\S]*High.*1,600/);
  assert.match(ok('budget', '--rules', '2014', ...p3), /might be deadly.*above 3\b/i);
});
test('names with commas', () => {
  const out = ok('rate', '--rules', '2014', ...p3, '--monsters', '1 Elf, Drow, 2 Ghoul');
  assert.match(out, /1 x Elf, Drow/); assert.match(out, /2 x Ghoul/);
});
test('creature from the notes', () => {
  const out = ok('rate', '--rules', '2024', ...p3, '--monsters', '3 Drowned [CR 1/2]');
  assert.match(out, /Total XP: 300/); assert.match(out, /hit points.*not include.*Drowned/i);
});
test('lair', () => {
  const party = ['--party', '15,15,15,15,15,15'];
  assert.match(ok('rate', '--rules', '2024', ...party, '--monsters', '1 Adult Red Dragon'), /Total XP: 18,000[\s\S]*20,000 XP in its lair/);
  assert.match(ok('rate', '--rules', '2024', ...party, '--monsters', '1 Adult Red Dragon [lair]'), /Total XP: 20,000/);
  fails('rate', '--rules', '2024', ...party, '--monsters', '1 Ghoul [lair]');
  fails('rate', '--rules', '2014', ...party, '--monsters', '1 Adult Red Dragon [lair]');
});
test('show, find and dice', () => {
  assert.match(ok('show', '--rules', '2014', 'ghoul'), /SRD 5\.1, page \d+[\s\S]*Claws/);
  assert.match(ok('find', '--rules', '2024', '--cr', '1/4-3', '--type', 'undead'), /Ghoul/);
  assert.match(ok('find', '--rules', '2024', '--cr', '30', '--type', 'ooze'), /No monsters match/);
  assert.match(ok('dice', '2d6+3'), /minimum 5, average 10, maximum 15/);
});
test('bad input', () => {
  assert.match(fails('rate', ...p3, '--monsters', '1 Ghoul'), /--rules/);
  assert.match(fails('rate', '--rules', '2014', ...p3, '--monsters', '2 Ghouls'), /Ghoul/);
  for (const m of ['Ghoul', '0 Ghoul', '', '1 Drowned [CR 1/3]']) fails('rate', '--rules', '2014', ...p3, '--monsters', m);
  fails('rate', '--rules', '5e', ...p3, '--monsters', '1 Ghoul');
  fails('budget', '--rules', '2024', '--party', '3,x');
  fails('nonsense');
});
```

- [ ] **Step 2:** Run `npm test`. Expected: FAIL, `cli.ts` not found.
- [ ] **Step 3: Implement `cli.ts`** with `parseArgs` from `node:util`. Split `--monsters` only at a comma that is followed by a count: `/,\s*(?=\d+\s)/`. Each item is a count from 1, a name, and at most one `[lair]` or `[CR n]`. `find` prints one line per monster: name, size and type, CR, XP, page. `budget` for 2014 prints the encounter CR range of each rating to two decimals, the highest single CR, and, for a low-level party, the warning's limits and how CRs below 1 count. `--help`, or no arguments, prints usage with code 0.
- [ ] **Step 4:** Run `npm test && npm run typecheck`. Expected: all pass.
- [ ] **Step 5: Add the build.** `build`: `esbuild src/encounter-builder/main.ts --bundle --platform=node --format=esm --target=node20 --outfile=skills/encounter-builder/scripts/encounter.mjs`.
- [ ] **Step 6: Smoke test.** Copy `skills/encounter-builder` to a folder named `with space` outside the repository, and from another working directory run its script with `show --rules 2014 Ghoul`. Expected: the stat block, exit code 0.
- [ ] **Step 7: Extend CI:** `npm run build`, then `git diff --exit-code -- skills`, then switch to Node 20 with `actions/setup-node` and repeat Step 6 under `$RUNNER_TEMP`.
- [ ] **Step 8:** Commit: `Add the encounter command line`.

---

### Task 5: The skill and the repository's rules

**Files:**
- Create: `skills/encounter-builder/SKILL.md`, `skills/encounter-builder/references/output-template.md`, `skills/encounter-builder/ATTRIBUTION.md`
- Modify: `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `.github/pull_request_template.md`
- Delete: `skills/.gitkeep`

**Interfaces:**
- Consumes: the five commands from Task 4.
- Produces: the skill folder that Task 6 installs.

- [ ] **Step 1: Write `ATTRIBUTION.md`.** Copy the four statements from the downloaded sources: page 1 of each SRD, <https://a5esrd.com/a5esrd>, and the head of <https://slyflourish.com/lazy_gm_resource_document.html>. For each, say which files or rules use it. State that the material was extracted and reformatted.
- [ ] **Step 2: Write `SKILL.md`,** starting from `skills/npc-maker/SKILL.md` in the sibling repository. Keep its Limits, its canon-reading rules and its checking steps, changed only where an encounter differs. Frontmatter: `name: encounter-builder`, `license: MIT AND CC-BY-4.0`, `metadata.version: "0.1.0"`. The description says what it does, that it supports the 2014 and 2024 rules, when to use it, and that it is not for running a fight, creating monsters or treasure. The body has the seven steps in the spec's section "The skill", with these made explicit:
  - Run the script as `node "<this skill's folder>/scripts/encounter.mjs" ...`.
  - The default difficulty: 2024 Moderate; 2014 Easy below average level 5, otherwise Medium.
  - A stat block from a file the GM pointed to: the rules in step 4 of the spec, including the `dice` check, the page reference and the matching rules version.
  - Every number is copied from script output, the notes or that file. No arithmetic, no statistics from memory.
  - Difficulty classes only from 5, 10, 15, 20, 25 and 30. Terrain damage only from an SRD stat block.
  - `[lair]` when the fight is in that creature's lair. The low-level warning is always shown.
- [ ] **Step 3: Write `references/output-template.md`:** the spec's template, the notes on its sections, and one worked example set in an invented place that is not Coldquay. Take every number in the example from real script output.
- [ ] **Step 4: Update the repository's rules** as listed under "Repository changes" in the spec, with both `AGENTS.md` additions word for word. The `AGENTS.md` tooling bullet now says that the tooling exists and how to build. `CONTRIBUTING.md` asks for Node.js 24 to develop, and says that using a skill needs only 20. It gains `npm ci`, `npm run typecheck`, `npm test`, `npm run build` and how to run the extractor.
- [ ] **Step 5: Verify.** `agentskills validate skills/encounter-builder` passes, `node scripts/check-links.mjs` passes, and `wc -l` shows `SKILL.md` under 500 lines.
- [ ] **Step 6:** Commit: `Add the encounter-builder skill`.

---

### Task 6: Benchmark

**Files:**
- Create: `samples/harbor-of-salt/` (four files copied unchanged from the sibling's `samples/harbor-of-salt/`, plus `party.md`), `evals/harbor-of-salt/encounter-builder-key.md`, `evals/harbor-of-salt/encounter-builder-results.md`
- Modify: `AGENTS.md`, whose Benchmarks section says there are none yet

- [ ] **Step 1: Write `party.md`:** Wren, Hask, Imre and Bly, each with an SRD class and level 3. No rules version and no other facts.
- [ ] **Step 2: Write and commit the key before any run:** the four cases, checks, protocol and pass mark from the spec, each check with a rule for counting it, in the form of the sibling's `npc-maker-key.md`. Name the traps: the tannery burned in Session 4, the bell was recast in Session 3, the salt line, and the three hold-back items. The prompt without the skill asks in plain words for everything that the checks score. Commit: `Add the encounter-builder benchmark key`.
- [ ] **Step 3: Smoke run** case 2 once on Haiku 5.5, with the headless recipe in the project memory `isolated-benchmark-runs`. Give the session file-writing tools and `Bash(node:*)`, so that the check for changed files can fail. Confirm in the log that it ran the script and could not reach `evals/`.
- [ ] **Step 4: Run the set:** four cases × three runs × Haiku 5.5 and Sonnet 5.6 with the skill, and cases 2 and 3 × three × both models without it. That is 36 runs, each in a fresh copy of the sample. Hash the folder before and after.
- [ ] **Step 5: Score against the key.** Rerun `rate` for every write-up and compare each statistic with the JSON.
- [ ] **Step 6: If the mark is missed,** revise the skill and rerun the arms with the skill, at most twice. A changed file, or a number without a source, blocks the release: stop and tell the maintainer if one remains after the second revision.
- [ ] **Step 7: Write the results** in the form of the sibling's `npc-maker-results.md`: verdict first, models, date, table, failures with examples, limits of the test.
- [ ] **Step 8:** Commit: `Record the encounter-builder benchmark`.

---

### Task 7: Pull request

- [ ] **Step 1:** Remove the spec and this plan from the branch. Confirm that everything worth keeping is in `AGENTS.md`, `CONTRIBUTING.md`, `ATTRIBUTION.md` or the evals.
- [ ] **Step 2:** Run every local check: `npm ci && npm run typecheck && npm test && npm run build && git diff --exit-code`, the validator, and the link check. All pass.
- [ ] **Step 3:** If pull request 1 is merged, rebase on `main` and target it. Otherwise target `repo-setup`.
- [ ] **Step 4:** Push, open the pull request with its template filled in and the benchmark verdict in the description, then watch CI and fix failures.
