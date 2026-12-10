---
name: skill-refactoring
description: "Review and tidy the structure of an agent skill (a folder with a SKILL.md) using the design-patterns rules: one job per skill, a description that routes, SKILL.md as a short entry point that sends each mode to its own reference, each rule kept in one file, deterministic steps in scripts, and no reference, mode or script that nothing needs. Runs a zero-dependency inventory script (frontmatter, line counts, how each file is reached from SKILL.md, broken links, rules repeated in two files), reads every file, reports findings by severity with the smaller structure for each, and changes files only after the user approves. Use when the user says 스킬 구조 정리해줘, 스킬 구성 깔끔하게 해줘, 이 스킬 리팩터링해줘, 스킬 과설계인지 봐줘, SKILL.md 너무 길어, 레퍼런스 나눠줘, 스킬 리뷰해줘, 'review this skill's structure', 'clean up this skill', 'is this skill over-engineered'. Not for writing a new skill from scratch (use skill-creator), or for refactoring code, including the code inside a skill's scripts (use design-patterns)."
metadata:
  version: 1.0.0
---

# Skill Refactoring

A skill is an instruction set for an agent, so the [design-patterns](../design-patterns/SKILL.md) rules apply to
it: an extra mode, reference or script is a cost paid on every run, earned only by a need that exists. This
skill reviews one skill folder against those rules, then fixes what the user approves.
The review works with this folder alone; the design-patterns links add background when that skill is installed
alongside.

The default answer is **leave the structure as it is**. A skill that works and reads top to bottom does not need
references, modes or scripts added to look organised.

## Step 1 — Inventory

Run the script on the skill folder (any folder with a `SKILL.md`):

```sh
node <this-skill>/scripts/skill-inventory.mjs <skill-dir>
```

It prints the frontmatter, every file with its line count and how SKILL.md reaches it (directly, only through
another file, or not at all), links to missing files, and long lines that appear in two files. `ERROR` lines break the skill (no name or description,
a name that differs from the folder, a link to a missing file inside it). `NOTE` lines need judgement, including
a description over the specification's 1024 characters, which some tools still accept. The script skips dot-files
and dot-folders such as `.env`, and does not check for missing tests.

## Step 2 — Read everything

The script sees shape, not meaning. Read SKILL.md and every reference, template and script it lists. Write down:

- **The job**: the one sentence the skill does. If it takes two unrelated sentences, that is a finding.
- **The modes**: each distinct request the skill handles, and what output each one produces
- **Who reads what, when**: which file is read in which mode and step
- **Sibling skills**: other skills the description or the user names, and where their jobs meet this one
- **What runs the same way every time**: steps the agent repeats mechanically

When the skill lives in a repository, also read how the repository lists skills (a README table, a link
script, CI checks); they move with any rename or split.

## Step 3 — Review

Check the skill against [skill-structure.md](references/skill-structure.md): the principles mapped to skill
parts, the red flags, and when to keep things as they are. Report findings in this order, each with the file and
line, what it costs the agent running the skill, and the smaller structure:

1. **Routing** — the description does not say when to use the skill, overlaps a sibling without a "Not for" line,
   or exceeds the spec limit; the name and folder differ
2. **Unearned structure** — a mode with no distinct output, a reference read in every mode, a wrapper skill that
   only forwards, a script that could be one command in SKILL.md
3. **Missing structure** — SKILL.md long because every mode's detail sits in it, a mechanical step done in prose
   every run, the same rule kept in two files
4. **Dead or hidden parts** — files nothing mentions, references reached only through another reference,
   broken links, steps that say "see above" across files
5. **Readability** — steps that are not in run order, instructions without a done condition, vague verbs
   ("handle", "process") where the step needs a concrete action

Give a verdict per finding: **remove, merge, move, split, add, or keep**. A short list of real findings is a
complete review; "no structural change needed" is a valid result.

## Step 4 — Propose, then wait

Show the user a change plan before editing:

```text
1. [move] SKILL.md:40-120 → references/report.md, read only in Report mode. SKILL.md 260 → 150 lines.
2. [remove] references/tips.md: nothing links to it; its two live rules move to SKILL.md Step 3.
3. [keep] scripts/fetch.py: deterministic and tested; no change.
Not now: splitting into two skills; the modes share Steps 1-2 and always run together.
```

Each line says what moves where and what it saves. Change nothing until the user approves; they may approve
some lines and not others.

## Step 5 — Apply and verify

For each approved line:

- Move text, do not rewrite it, unless the finding was about the wording. Keep every rule that was there; a
  restructure that drops a rule is a regression.
- When a file moves or is renamed, update every link to it, inside the skill and outside (README, AGENTS.md,
  other skills).
- Keep the frontmatter `name` equal to the folder name. If the description changes, keep its trigger phrases.

Then run the inventory again and compare: no new `ERROR`, and each `NOTE` you set out to fix is gone. Run the
skill's own tests and the repository's checks (for example a Markdown link check). Report what changed, the
before and after line counts, and any check that could not run.

## Rules

- One fact, one file. Other files link to it.
- SKILL.md is the entry point: when to use, the steps, and which reference to read at which step. Detail that
  only one mode needs goes in that mode's reference.
- A reference is one level from SKILL.md. Deeper nesting means the agent may never open it.
- Mechanical steps that must come out the same every time belong in a script with a test; judgement stays in
  prose.
- Do not add structure for a mode, platform or variant that does not exist yet. Note the trigger instead.
- Split a skill only when its parts have different triggers and are used apart. Merge two skills that are always
  invoked together and share their inputs.
