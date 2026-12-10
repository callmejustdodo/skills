# Code: readability below the structure

Read this in the code review mode, after the structural findings. It covers what a reader meets inside a module:
names, functions, errors, boundaries, comments and tests. The principles come from Robert C. Martin's
*Clean Code*, weighed against John Ousterhout's *A Philosophy of Software Design*. Where the two disagree, this
file follows the one that adds less indirection.

The same rule as the patterns applies: a finding costs a reader something today. "It could be shorter" is not a
finding.

## Kept, as review cues

| Principle | Cue in the code | Usual fix | Over-correction to avoid |
|---|---|---|---|
| **Names reveal intent** | A name needs a comment, or the reader must open the body to learn what it holds: `data`, `tmp`, `flag`, `d` for a day count | Rename to the domain term: `daysUntilExpiry`, `unpaidInvoices` | Names that restate the type or spell out the whole implementation |
| **One level of abstraction per function** | Business steps and low-level detail interleaved: `applyDiscount()` next to string slicing and index arithmetic | Pull the detail into a named helper, so the function reads as steps at one level | Extracting every two lines; a helper used once whose name says less than its body |
| **Command–query separation** | A function that answers a question also changes state: `isValid()` that saves, `getUser()` that creates one | Split into a query and a command, or rename so the side effect is visible | Splitting where the combined operation must be atomic (pop, compare-and-set) |
| **No hidden side effects** | A call does more than its name says: `checkPassword()` also starts a session | Rename to say it, or move the effect to the caller | — |
| **Errors are explicit** | `null` or `-1` returned for failure and checked (or not) at every caller; errors caught and dropped | Throw, or return a result type the caller must handle; let it propagate to the layer that can act | Wrapping every call in try/catch; custom exception types nobody catches separately |
| **Boundaries are wrapped** | A third-party type or SDK call appears across many files | One module owns the dependency and exposes our types (Adapter, see [code-patterns.md](code-patterns.md)) | Wrapping a library used in one place, or one we will never swap or fake |
| **Tests are readable and independent** | A test needs other tests to run first, sleeps, hits the network, or asserts on ten things at once | One behavior per test, arranged in the test, fast and repeatable on any machine (F.I.R.S.T.: fast, independent, repeatable, self-validating, timely) | A test per private method; mocks for everything, so the test checks the mocks |
| **Leave it a little cleaner** | The diff touches a function with a bad name or a dead branch | Fix what the change already touches | Drive-by refactors of untouched files that bloat the diff |

## Left out, on purpose

These rules are in the book and are not findings here. Agent-written code over-applies them, and following them
literally produces many shallow functions: the indirection this skill exists to stop.

- **A line limit per function.** Length is not the cost; mixed levels of abstraction and unclear names are. A long
  function that reads top to bottom as one level of steps is fine.
- **An argument count limit.** Three related arguments are clearer than a one-use parameter object. Flag a long
  or easily swapped argument list, or a boolean that switches between two behaviors, not a number.
- **"Comments are a failure."** A comment that explains *why* (a constraint, a workaround, a rejected approach, a
  unit) is worth keeping. Flag comments that restate the code or have gone stale.
- **Splitting until each function does one tiny thing.** Prefer deep modules: a small interface over a lot of
  behavior. A helper whose interface is as complicated as its body adds cost without hiding anything.

## Findings

Report readability findings after the four structural categories in SKILL.md, under **5. Readability**. Each
needs a file and line, what the reader has to work out that they should not have to, and the smaller fix (usually
a rename, a moved line, or an inlined helper). Verdict: rename, inline, split, or keep.

Do not raise a readability finding about code the diff does not touch unless it blocks understanding the change.
Style a formatter or linter would catch is not a finding; point to the tool instead.
