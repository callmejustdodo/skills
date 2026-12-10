# Skill structure: principles, red flags, and when to keep it

Read this in Step 3. It maps the design-patterns rules onto the parts of a skill. The patterns themselves are in
[code-patterns.md](../../design-patterns/references/code-patterns.md) and
[agent-teams.md](../../design-patterns/references/agent-teams.md); this file only says how they land on a skill.

A skill is loaded in stages. Only the frontmatter `name` and `description` sit in every conversation. SKILL.md is
read when the skill triggers. References, templates and scripts are read or run only when SKILL.md sends the
agent to them. Every structural choice is about what gets loaded when, and what the agent has to work out on its
own.

## The parts and the pattern each one plays

| Part | Plays | Earns its place when | Not earned when |
|---|---|---|---|
| `description` | **Routing** (Simple Factory over all skills): the model picks a skill from it | It says what the skill does, when to use it (trigger phrases in the user's languages), and what it is not for | It describes the internals, or it overlaps a sibling skill with no "Not for" line |
| SKILL.md | **Facade**: one entry point over the steps, references and scripts | It reads as the run order: when to use, steps, which file to open at which step | It holds every mode's detail, so each run loads text it does not need |
| Modes table | **Strategy** selection: request kind → output → reference | Modes have different outputs and read different references | One mode, or modes that produce the same output |
| `references/` | **Lazy-loading Proxy**: detail loaded only when a step needs it | Each file is read in a named step or mode, one level from SKILL.md | It is read in every run (then it belongs in SKILL.md), or reached only through another reference |
| Templates | **Builder** parts: the output's fixed shape | The output has a fixed shape the user checks against | A template with one field, or one the agent rewrites every time |
| `scripts/` | A **function**, not an agent: same input, same output | The step is mechanical, repeated, and easy to get wrong in prose (parsing, API calls, counting, file moves); it has a test | It wraps one shell command, or it hides judgement the agent should make |
| `.env` / config | **Dependency injection**: personal values passed in, not hard-coded | The skill needs keys, IDs or paths that differ per user | Values that are the same for everyone |
| Sibling skills | **Composition**: one skill calls or hands off to another | The other skill owns a job this one needs, and the handoff is named | Copying the sibling's rules into this skill |

## SOLID for one skill

| Principle | For a skill | Cue that it is violated | Usual fix |
|---|---|---|---|
| **SRP** | One job, one reason to change | The description needs "and also"; two groups of steps share no inputs or outputs | Split into two skills, or cut the second job |
| **OCP** | Adding a mode should not mean editing every step | Each step has an "if mode X" branch | A modes table pointing to one reference per mode |
| **LSP** | A sibling skill that fills the same role keeps the same contract | Two skills hand off with different output shapes; the caller has to translate | Fix the handoff: name the file or fields that pass between them |
| **ISP** | Each mode reads only what it needs | One large reference read in every mode, most of it unused | Split the reference by mode |
| **DIP** | The skill depends on capabilities, not one setup | Absolute paths, one person's account names or a specific tool name with no fallback written into steps | Put per-user values in `.env`; name the capability and the fallback |

## Red flags

Each of these is a finding unless Step 2 showed a reason for it.

- A reference nothing mentions, or one reached only through another reference
- The same rule, limit or table in SKILL.md and in a reference, or in two references
- SKILL.md past roughly 500 lines, or a reference past roughly 300 without a contents list at the top
- A modes table with one mode, or two modes whose outputs are the same
- A reference that every mode reads: it is SKILL.md content kept elsewhere
- A script that only runs one command, or a script with no test
- A prose step that does the same counting, parsing or formatting every run, and goes wrong sometimes
- A skill whose whole body is "run skill X": that is a trigger phrase on skill X
- Two skills always invoked together with the same inputs
- A description over the specification's 1024 characters, one with no trigger phrases, or one that explains how
  the skill works instead of when to use it
- Frontmatter `name` different from the folder name
- Steps written as background ("it is important to…") instead of actions with a done condition
- Instructions that point across files with "see above" or "as mentioned", which break when a file is read alone
- Personal values (accounts, keys, home paths) written into SKILL.md

## When to keep it as it is

Keep the structure when all of these hold: SKILL.md reads in run order and is short enough to read whole, every
file is reached from SKILL.md in one step, no rule lives in two places, and nothing the agent repeats by hand
goes wrong. A skill of one SKILL.md and nothing else is often the right shape.

Do not split a short SKILL.md into references to look organised. Each extra file is a read the agent may skip.
Move detail out only when a mode does not need it, or when SKILL.md stops reading as a sequence of steps.

## Choosing between moves

| Symptom | Smallest move |
|---|---|
| SKILL.md long because of one mode's detail | Move that mode's detail to one reference; leave a one-line pointer in the step |
| SKILL.md long because the steps are long | Tighten the steps first; move only tables and examples |
| Two references overlap | Merge them, or give the shared part to one and link from the other |
| A rule repeated in two files | Keep it in the file of the step that applies it; link from the other |
| A mechanical step done in prose | A script with a test, and one line in the step that runs it |
| Two jobs in one skill, used apart | Split into two skills; each description names the other in "Not for" |
| Two skills always used together | Merge; keep both sets of trigger phrases |
| A skill that only forwards | Delete it; add its trigger phrases to the target skill |
