#!/usr/bin/env node
// Lists what a skill folder holds and flags the structural problems a script can see for certain.
//
//   node skill-inventory.mjs <skill-dir> [<skill-dir> ...]   one report per skill
//   node skill-inventory.mjs --json <skill-dir>              the same, as JSON
//
// For each skill: frontmatter (name, description length), SKILL.md length, every file with its line count and
// how SKILL.md reaches it (linked directly, only through another file, or not at all), links that point to
// missing files, and long lines repeated in two files. Judgement (is a mode earned, does a rule belong here)
// is left to the agent reading the report. Exits 1 when a skill has an error, 0 when it has only notes.
// Needs Node.js 18+ and no packages.
import { existsSync, readdirSync, readFileSync, realpathSync, statSync } from 'node:fs';
import path from 'node:path';

const SKIPPED = new Set(['node_modules', '.venv', '__pycache__', 'dist', 'build', 'coverage', '.git', '.pytest_cache']);
const SKILL_MD_LINES = 500;   // Anthropic's guidance for SKILL.md; past it, move detail to references
const REFERENCE_LINES = 300;  // a reference this long needs a contents list at the top
const DESCRIPTION_CHARS = 1024; // Agent Skills specification limit for the description field
const NAME = /^[a-z0-9]+(-[a-z0-9]+)*$/u;
const DUPLICATE_MIN = 80;     // characters; shorter repeated lines are usually boilerplate
const MARKDOWN = /\.(md|markdown)$/iu;
const CODE = /\.(mjs|cjs|js|ts|py|sh)$/iu;
// Files a skill carries that nothing needs to mention: packaging, licences, generated or saved data.
const UNMENTIONED_OK = /(^|\/)(LICENSE[^/]*|README\.md|CHANGELOG\.md|package(-lock)?\.json|tsconfig[^/]*\.json|[^/]+\.config\.[a-z]+|requirements[^/]*\.txt|pyproject\.toml|uv\.lock|\.env\.example)$/u;

// Every file under dir, following symlinks. Folders that cannot be read become notes instead of a crash.
function walk(dir, problems, base = dir, seen = new Set()) {
  const files = [];
  let entries;
  try {
    const real = realpathSync(dir);
    if (seen.has(real)) return files; // a symlink loop
    seen.add(real);
    entries = readdirSync(dir, { withFileTypes: true });
  } catch (error) {
    problems.push(`Could not read ${path.relative(base, dir) || '.'}: ${error.code ?? error.message}.`);
    return files;
  }
  for (const entry of entries) {
    if (entry.name.startsWith('.') || SKIPPED.has(entry.name)) continue;
    const full = path.join(dir, entry.name);
    let stat;
    try {
      stat = statSync(full);
    } catch (error) {
      problems.push(`Could not read ${path.relative(base, full)}: ${error.code ?? error.message}.`);
      continue;
    }
    if (stat.isDirectory()) files.push(...walk(full, problems, base, seen));
    else if (stat.isFile()) files.push(path.relative(base, full).split(path.sep).join('/'));
  }
  return files.sort();
}

// The file's text, or undefined for binary content. A file that cannot be read becomes a note.
function readText(full, file, problems) {
  try {
    const buffer = readFileSync(full);
    if (buffer.subarray(0, 8000).includes(0)) return undefined;
    return buffer.toString('utf8').replace(/^﻿/u, '');
  } catch (error) {
    problems.push(`Could not read ${file}: ${error.code ?? error.message}.`);
    return undefined;
  }
}

function scalar(value) {
  if (value.startsWith('"')) {
    try { return JSON.parse(value); } catch { return value; }
  }
  if (value.startsWith("'") && value.endsWith("'") && value.length > 1) return value.slice(1, -1).replace(/''/gu, "'");
  return value;
}

// Top-level keys of the YAML frontmatter, including folded (>), literal (|) and plain multi-line values.
function frontmatter(text) {
  const match = text.match(/^---\r?\n([\s\S]*?)\r?\n---/u);
  if (!match) return null;
  const fields = {};
  const lines = match[1].split(/\r?\n/u);
  for (let i = 0; i < lines.length; i += 1) {
    const field = lines[i].match(/^([A-Za-z_-]+):\s*(.*)$/u);
    if (!field) continue;
    const continuation = [];
    while (i + 1 < lines.length && (/^\s+\S/u.test(lines[i + 1]) || lines[i + 1].trim() === '')) {
      continuation.push(lines[i + 1].trim());
      i += 1;
    }
    let value = field[2].trim();
    if (/^[>|][+-]?$/u.test(value)) {
      const joiner = value.startsWith('>') ? ' ' : '\n';
      value = continuation.join(joiner).replace(/\s+$/u, '');
    } else if (continuation.length && value !== '') {
      value = [value, ...continuation.filter(Boolean)].join(' ');
    }
    fields[field[1]] = value === '' ? '' : scalar(value);
  }
  return fields;
}

// True when token appears in text as a whole path, not inside a longer name ("data.md" does not contain "a.md").
function containsPath(text, token) {
  const escaped = token.replace(/[.*+?^${}()|[\]\\]/gu, '\\$&');
  // A slash before is fine (`$DIR/scripts/run.sh`); a letter, digit or hyphen is part of a longer name.
  return new RegExp(`(^|[^\\w-])${escaped}(?![\\w/-]|\\.\\w)`, 'u').test(text);
}

// Relative paths a file mentions: Markdown links, and bare paths such as `scripts/run.py` in prose or code.
function mentions(text, fromFile, files) {
  const found = new Set();
  const fromDir = path.posix.dirname(fromFile);
  const clean = text.replace(/<!--[\s\S]*?-->/gu, '');
  // Links inside code are examples, not links.
  const prose = clean.replace(/```[\s\S]*?```/gu, '').replace(/`[^`\n]*`/gu, '');
  for (const [, target] of prose.matchAll(/\]\(([^)\s#]+)(?:#[^)]*)?\)/gu)) {
    // External links, and site-absolute paths that only resolve on a host.
    if (/^[a-z]+:/iu.test(target) || target.startsWith('/')) continue;
    let decoded = target;
    try { decoded = decodeURI(target); } catch { /* a bare % stays as written */ }
    found.add({ target: path.posix.normalize(path.posix.join(fromDir, decoded)), link: true });
  }
  for (const file of files) {
    if (file === fromFile) continue;
    const relativeToFrom = path.posix.relative(fromDir, file);
    const base = path.posix.basename(file);
    const unique = files.filter((f) => path.posix.basename(f) === base).length === 1;
    if (containsPath(clean, file) || containsPath(clean, relativeToFrom)
      || (unique && CODE.test(file) && containsPath(clean, base))) {
      found.add({ target: file, link: false });
      continue;
    }
    // A code file imported by another code file: `from deck import`, `import './deck.mjs'`, `source lib.sh`.
    if (CODE.test(fromFile) && CODE.test(file)) {
      let target = file.replace(/\.[^.]+$/u, '');
      if (path.posix.basename(target) === 'index') target = path.posix.dirname(target);
      const stem = path.posix.basename(target).replace(/\.[^.]+$/u, '').replace(/[.*+?^${}()|[\]\\]/gu, '\\$&');
      const name = `(?<![\\w-])${stem}(?![\\w-])`;
      const python = new RegExp(`^\\s*(import\\s+[\\w.]*${name}|from\\s+[\\w.]*${name}\\s+import|from\\s+\\.+\\s+import\\s+[^\\n]*${name})`, 'mu');
      const quoted = new RegExp(`^\\s*(import|export|const|let|var|from)\\b[^\\n]*?(from\\s*|import\\s*\\(?\\s*|require\\(\\s*)["'][^"'\\n]*${name}(\\.[a-z]+)?["']`, 'mu');
      const bare = new RegExp(`^\\s*import\\s+["'][^"'\\n]*${name}(\\.[a-z]+)?["']`, 'mu');
      const shell = new RegExp(`^\\s*(source|\\.)\\s+\\S*${name}\\.sh\\b`, 'mu');
      if (python.test(clean) || quoted.test(clean) || bare.test(clean) || shell.test(clean)) found.add({ target: file, link: false });
    }
  }
  return [...found];
}

function inspect(skillDir) {
  const dir = path.resolve(skillDir);
  const report = { skill: path.basename(dir), path: dir, errors: [], notes: [], files: [] };
  const skillFile = path.join(dir, 'SKILL.md');
  if (!existsSync(skillFile)) {
    report.errors.push('No SKILL.md in this folder.');
    return report;
  }

  const problems = [];
  const files = walk(dir, problems);
  const texts = new Map();
  for (const file of files) {
    const text = readText(path.join(dir, file), file, problems);
    if (text !== undefined) texts.set(file, text);
  }
  report.notes.push(...problems);
  const skillText = texts.get('SKILL.md');
  if (skillText === undefined) {
    report.errors.push('SKILL.md could not be read as text.');
    return report;
  }

  const meta = frontmatter(skillText);
  if (!meta) report.errors.push('SKILL.md has no YAML frontmatter.');
  else {
    report.name = meta.name;
    report.descriptionChars = (meta.description ?? '').length;
    if (!meta.name) report.errors.push('Frontmatter has no name.');
    else {
      if (meta.name !== report.skill) report.errors.push(`Frontmatter name "${meta.name}" differs from the folder name "${report.skill}".`);
      if (!NAME.test(meta.name) || meta.name.length > 64) report.errors.push(`Name "${meta.name}" is not lowercase letters, digits and single hyphens, at most 64 characters.`);
    }
    if (!meta.description) report.errors.push('Frontmatter has no description.');
    else if (meta.description.length > DESCRIPTION_CHARS) {
      report.notes.push(`Description is ${meta.description.length} characters; the Agent Skills specification allows ${DESCRIPTION_CHARS}.`);
    }
  }

  // How each file is reached from SKILL.md: breadth-first over mentions.
  const depth = new Map([['SKILL.md', 0]]);
  const queue = ['SKILL.md'];
  while (queue.length) {
    const current = queue.shift();
    const text = texts.get(current);
    if (text === undefined) continue;
    for (const { target } of mentions(text, current, files)) {
      if (files.includes(target) && !depth.has(target)) {
        depth.set(target, depth.get(current) + 1);
        queue.push(target);
      }
    }
  }

  // Broken links in every Markdown file, reached or not.
  for (const [file, text] of texts) {
    if (!MARKDOWN.test(file)) continue;
    for (const { target, link } of mentions(text, file, files)) {
      if (!link || files.includes(target) || existsSync(path.join(dir, target))) continue;
      const message = `${file} links to ${target}, which does not exist.`;
      // A template's links point at files the filled-in copy will sit next to; a link out of the folder
      // points at something installed alongside, which may be missing on this machine.
      if (/template/iu.test(file)) report.notes.push(`${message} (template placeholder?)`);
      else if (target.startsWith('../')) report.notes.push(`${message} It is outside the skill folder; the skill must work without it.`);
      else report.errors.push(message);
    }
  }

  for (const file of files) {
    const text = texts.get(file);
    const lines = text === undefined ? null : text.split(/\r?\n/u).length;
    const reach = depth.has(file) ? depth.get(file) : null;
    report.files.push({ file, lines, reach });
    if (file === 'SKILL.md') {
      if (lines > SKILL_MD_LINES) report.notes.push(`SKILL.md has ${lines} lines; past ${SKILL_MD_LINES}, move detail into references.`);
      continue;
    }
    const isTest = /(^|\/)(tests?|fixtures)\//u.test(file) || /(^|\/)test_|\.test\./u.test(file);
    const shouldBeMentioned = (MARKDOWN.test(file) || CODE.test(file)) && !UNMENTIONED_OK.test(file);
    if (reach === null && !isTest && shouldBeMentioned) report.notes.push(`${file} is not mentioned from SKILL.md or any file it reaches.`);
    else if (reach > 1 && MARKDOWN.test(file)) report.notes.push(`${file} is reached only through another reference (depth ${reach}); agents may read it partially or not at all.`);
    if (lines && MARKDOWN.test(file) && lines > REFERENCE_LINES) {
      const top = text.split(/\r?\n/u).slice(0, 40).join('\n');
      if (!/^#{2,3}\s+(contents|table of contents|목차)/imu.test(top)) report.notes.push(`${file} has ${lines} lines and no contents list near the top.`);
    }
  }

  // Long lines that appear in two files: the same rule kept in two places.
  const seen = new Map();
  for (const [file, text] of texts) {
    if (!MARKDOWN.test(file)) continue;
    let inFence = false; // the opening fence while inside a code block
    for (const raw of text.split(/\r?\n/u)) {
      const fence = raw.match(/^\s*(`{3,}|~{3,})/u);
      if (fence) {
        if (!inFence) inFence = fence[1];
        else if (fence[1][0] === inFence[0] && fence[1].length >= inFence.length) inFence = false;
        continue;
      }
      // Drop list, quote and table markers, not text that starts with a number.
      const line = raw.trim().replace(/^(?:[-*+>|]\s*|\d+[.)]\s+)+/u, '');
      if (inFence || line.length < DUPLICATE_MIN) continue;
      const owners = seen.get(line) ?? new Set();
      owners.add(file);
      seen.set(line, owners);
    }
  }
  for (const [line, owners] of seen) {
    if (owners.size > 1) report.notes.push(`Same line in ${[...owners].join(' and ')}: "${line.slice(0, 70)}…"`);
  }
  report.notes = [...new Set(report.notes)];
  return report;
}

function print(report) {
  const out = [`# ${report.skill}`, ''];
  if (report.name !== undefined) out.push(`name: ${report.name}   description: ${report.descriptionChars} chars`, '');
  if (report.files.length) {
    out.push('| file | lines | reached from SKILL.md |', '|---|---|---|');
    for (const { file, lines, reach } of report.files) {
      const how = reach === 0 ? '(entry)' : reach === 1 ? 'directly' : reach === null ? 'no' : `through ${reach - 1} other file(s)`;
      out.push(`| ${file} | ${lines ?? 'binary'} | ${how} |`);
    }
    out.push('');
  }
  for (const error of report.errors) out.push(`ERROR ${error}`);
  for (const note of report.notes) out.push(`NOTE  ${note}`);
  if (!report.errors.length && !report.notes.length) out.push('No structural problems a script can see.');
  return out.join('\n');
}

const args = process.argv.slice(2);
const json = args.includes('--json');
const dirs = args.filter((a) => a !== '--json');
if (!dirs.length) {
  console.error('Usage: node skill-inventory.mjs [--json] <skill-dir> [<skill-dir> ...]');
  process.exit(2);
}
const reports = dirs.map((d) => (existsSync(d) && statSync(d).isDirectory()
  ? inspect(d)
  : { skill: d, path: d, errors: ['Not a directory.'], notes: [], files: [] }));
console.log(json ? JSON.stringify(reports, null, 2) : reports.map(print).join('\n\n'));
process.exit(reports.some((r) => r.errors.length) ? 1 : 0);
