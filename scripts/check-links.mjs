#!/usr/bin/env node
// Checks that relative links in Markdown files point to files that exist.
// It does not check heading anchors or external URLs. No dependencies.
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const SKIP_DIRS = new Set(['.git', 'node_modules', 'private', '.venv']);

// The target of an inline link or image: ](target) or ](target "title").
const INLINE = /\]\(\s*(<[^>]*>|[^\s)]+)(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)/g;
// A reference definition: [id]: target
const REFERENCE = /^\s{0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)/;

function markdownFiles(dir) {
  const found = [];
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) {
      if (!SKIP_DIRS.has(entry.name)) found.push(...markdownFiles(path));
    } else if (entry.name.toLowerCase().endsWith('.md')) {
      found.push(path);
    }
  }
  return found;
}

function resolves(file, rawTarget) {
  let target = rawTarget.replace(/^<|>$/g, '');
  // Skip URLs with a scheme, protocol-relative URLs and same-page anchors.
  if (/^[a-z][a-z0-9+.-]*:/i.test(target) || target.startsWith('//') || target.startsWith('#')) return true;
  target = target.split('#')[0].split('?')[0];
  if (!target) return true;
  try {
    target = decodeURIComponent(target);
  } catch {
    // Keep the target as written.
  }
  const path = target.startsWith('/')
    ? join(root, target.replace(/^\/+/, ''))
    : resolve(dirname(file), target);
  // A link that leaves the repository is broken for everyone else.
  if (relative(root, path).startsWith('..')) return false;
  return existsSync(path);
}

const files = markdownFiles(root);
const broken = [];
let checked = 0;

for (const file of files) {
  let fence = null;
  const lines = readFileSync(file, 'utf8').split(/\r?\n/);
  lines.forEach((line, index) => {
    const marker = line.match(/^\s*(`{3,}|~{3,})/);
    if (marker) {
      if (!fence) fence = marker[1];
      else if (line.trim()[0] === fence[0] && /^(`+|~+)$/.test(line.trim()) && line.trim().length >= fence.length) fence = null;
      return;
    }
    if (fence) return;
    const text = line.replace(/`[^`]*`/g, '');
    const targets = [...text.matchAll(INLINE)].map((match) => match[1]);
    const reference = text.match(REFERENCE);
    if (reference) targets.push(reference[1]);
    for (const target of targets) {
      checked += 1;
      if (!resolves(file, target)) {
        broken.push(`${relative(root, file).replaceAll('\\', '/')}:${index + 1}: broken link -> ${target}`);
      }
    }
  });
}

if (broken.length > 0) {
  console.error(broken.join('\n'));
  console.error(`\n${broken.length} broken link(s) in ${files.length} Markdown files.`);
  process.exit(1);
}
console.log(`Checked ${checked} link(s) in ${files.length} Markdown files. All resolve.`);
