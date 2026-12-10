// Run with: node --test skill-refactoring/tests/skill-inventory.test.mjs
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';

const script = fileURLToPath(new URL('../scripts/skill-inventory.mjs', import.meta.url));
const temporary = [];
after(() => temporary.forEach((directory) => rmSync(directory, { recursive: true, force: true })));

function skill(name, files) {
  const parent = mkdtempSync(path.join(os.tmpdir(), 'skill-inventory-'));
  temporary.push(parent);
  const root = path.join(parent, name);
  for (const [file, content] of Object.entries(files)) {
    const target = path.join(root, file);
    mkdirSync(path.dirname(target), { recursive: true });
    writeFileSync(target, content);
  }
  return root;
}

function run(dir) {
  const result = spawnSync(process.execPath, [script, '--json', dir], { encoding: 'utf8' });
  return { code: result.status, report: JSON.parse(result.stdout)[0] };
}

const head = (name, description = 'Does one thing. Use when the user says do the thing.') =>
  `---\nname: ${name}\ndescription: "${description}"\n---\n\n# Title\n`;

test('a clean skill has no errors or notes', () => {
  const dir = skill('clean', {
    'SKILL.md': `${head('clean')}\nRead [the guide](references/guide.md). Run \`scripts/run.py\`.\n`,
    'references/guide.md': '# Guide\n',
    'scripts/run.py': 'from helper import x\n',
    'scripts/helper.py': 'x = 1\n',
    'tests/test_run.py': 'import run\n',
  });
  const { code, report } = run(dir);
  assert.equal(code, 0);
  assert.deepEqual(report.errors, []);
  assert.deepEqual(report.notes, []);
  assert.equal(report.files.find((f) => f.file === 'scripts/helper.py').reach, 2);
});

test('name mismatch, missing description and broken link are errors', () => {
  const dir = skill('folder', {
    'SKILL.md': '---\nname: other\n---\n\nSee [missing](references/missing.md).\n',
  });
  const { code, report } = run(dir);
  assert.equal(code, 1);
  assert.match(report.errors.join('\n'), /differs from the folder name/u);
  assert.match(report.errors.join('\n'), /no description/u);
  assert.match(report.errors.join('\n'), /references\/missing\.md, which does not exist/u);
});

test('orphans, deep references, long descriptions and repeated lines are notes', () => {
  const rule = 'Always confirm the amount and the recipient with the user before sending any payment request.';
  const dir = skill('notes', {
    'SKILL.md': `${head('notes', 'x'.repeat(1100))}\nRead [a](references/a.md).\n\n- ${rule}\n`,
    'references/a.md': `# A\n\nThen read [b](b.md).\n\n${rule}\n`,
    'references/b.md': '# B\n',
    'references/orphan.md': '# Orphan\n',
    'LICENSE': 'MIT\n',
  });
  const { code, report } = run(dir);
  assert.equal(code, 0);
  const notes = report.notes.join('\n');
  assert.match(notes, /1100 characters/u);
  assert.match(notes, /references\/orphan\.md is not mentioned/u);
  assert.match(notes, /references\/b\.md is reached only through another reference/u);
  assert.match(notes, /Same line in SKILL\.md and references\/a\.md/u);
  assert.doesNotMatch(notes, /LICENSE/u);
});

test('links in code and in templates do not count as broken', () => {
  const dir = skill('code-links', {
    'SKILL.md': `${head('code-links')}\nUse [the template](templates/report.md).\n\n\`\`\`md\n[x](nowhere.md)\n\`\`\`\n`,
    'templates/report.md': 'Full list in [all.csv](all.csv).\n',
  });
  const { code, report } = run(dir);
  assert.equal(code, 0);
  assert.deepEqual(report.errors, []);
  assert.match(report.notes.join('\n'), /template placeholder/u);
});

test('a folder without SKILL.md is an error', () => {
  const dir = skill('empty', { 'README.md': '# x\n' });
  const { code, report } = run(dir);
  assert.equal(code, 1);
  assert.match(report.errors[0], /No SKILL\.md/u);
});

test('folded, literal, plain multi-line and quoted descriptions are read whole', () => {
  const long = 'word '.repeat(220).trim();
  const folded = skill('folded', { 'SKILL.md': `﻿---\nname: folded\ndescription: >\n  ${long.slice(0, 600)}\n  ${long.slice(600)}\n---\n` });
  assert.ok(run(folded).report.descriptionChars > 1024);
  const plain = skill('plain', { 'SKILL.md': '---\nname: plain\ndescription: first line\n  second line\n---\n' });
  assert.equal(run(plain).report.descriptionChars, 'first line second line'.length);
  const quoted = skill('quoted', { 'SKILL.md': '---\nname: quoted\ndescription: "a" and "b"\n---\n' });
  assert.equal(run(quoted).report.descriptionChars, '"a" and "b"'.length);
});

test('a bare percent sign in a link does not crash', () => {
  const dir = skill('percent', { 'SKILL.md': `${head('percent')}\nSee [x](50%.md).\n` });
  const { code, report } = run(dir);
  assert.equal(code, 1);
  assert.match(report.errors.join('\n'), /50%\.md, which does not exist/u);
});

test('a symlinked SKILL.md and an unreadable folder are handled', () => {
  const source = skill('source', { 'SKILL.md': head('linked') });
  const dir = skill('linked', { 'references/locked/a.md': '# A\n' });
  symlinkSync(path.join(source, 'SKILL.md'), path.join(dir, 'SKILL.md'));
  chmodSync(path.join(dir, 'references/locked'), 0o000);
  try {
    const { code, report } = run(dir);
    assert.equal(code, 0);
    assert.equal(report.name, 'linked');
    if (process.getuid?.() !== 0) assert.match(report.notes.join('\n'), /Could not read references\/locked/u);
  } finally {
    chmodSync(path.join(dir, 'references/locked'), 0o755);
  }
});

test('a name inside a longer name does not count as a mention', () => {
  const dir = skill('boundary', {
    'SKILL.md': `${head('boundary')}\nRead [x](references/x.md). Run \`scripts/prerun.py\`.\n`,
    'references/x.md': 'Load data.md first.\n',
    'references/data.md': '# Data\n',
    'references/a.md': '# A\n',
    'scripts/prerun.py': 'from . import helper\nimport "./my-util.js"\n',
    'scripts/helper.py': 'x = 1\n',
    'scripts/util.py': 'y = 1\n',
    'scripts/run.py': 'z = 1\n',
  });
  const notes = run(dir).report.notes.join('\n');
  assert.match(notes, /references\/a\.md is not mentioned/u);
  assert.match(notes, /scripts\/util\.py is not mentioned/u);
  assert.match(notes, /scripts\/run\.py is not mentioned/u);
  assert.doesNotMatch(notes, /scripts\/helper\.py/u);
});

test('broken links are checked in unreached files; links out of the folder are notes', () => {
  const dir = skill('orphan-links', {
    'SKILL.md': `${head('orphan-links')}\nBackground: [other](../other-skill/SKILL.md).\n`,
    'notes.md': 'See [b](gone.md) and [site](/docs/x.md).\n',
  });
  const { code, report } = run(dir);
  assert.equal(code, 1);
  assert.match(report.errors.join('\n'), /notes\.md links to gone\.md/u);
  assert.doesNotMatch(report.errors.join('\n'), /docs\/x\.md|other-skill/u);
  assert.match(report.notes.join('\n'), /outside the skill folder/u);
});

test('extension-less text files are text, and numbers at line start are kept', () => {
  const rule = '3.5 seconds is the timeout every request in this skill waits before it reports a failure.';
  const dir = skill('text', {
    'SKILL.md': `${head('text')}\n${rule}\n\nSee [r](references/r.md).\n`,
    'references/r.md': `${rule.replace('3.5', '9.5')}\n`,
    'LICENSE': 'MIT License\n',
  });
  const { report } = run(dir);
  assert.equal(report.files.find((f) => f.file === 'LICENSE').lines, 2);
  assert.doesNotMatch(report.notes.join('\n'), /Same line/u);
});

test('a path after a variable or placeholder folder counts as a mention', () => {
  const dir = skill('prefixed', {
    'SKILL.md': `${head('prefixed')}\n\`node <this-skill>/scripts/a.mjs\` then \`bash "$S/b.sh"\`.\n`,
    'scripts/a.mjs': '',
    'scripts/b.sh': '',
  });
  assert.deepEqual(run(dir).report.notes, []);
});
