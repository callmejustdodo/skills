---
name: design-patterns
description: "Use SOLID and the GoF patterns to decide and review when an agent writes code or sets up an agent team. Decides whether a change needs a pattern at all, names the pattern so the instruction pins the structure, reviews a diff for SOLID violations and unearned abstractions, checks readability (names, abstraction levels, side effects, errors, tests), records the decision as a short ADR, and applies the same rules to agent roles, tool sets, handoffs and orchestration. Use when the user says 디자인 패턴 적용해줘, 이거 무슨 패턴 써야 돼, 패턴으로 리팩터링해줘, 과설계인지 봐줘, SOLID 위반 찾아줘, 클린코드 관점에서 봐줘, 설계 리뷰해줘, 에이전트 팀 구성해줘, 에이전트 역할 나눠줘, 서브에이전트 설계 봐줘, 'which pattern fits here', 'is this over-engineered', 'review this design', 'design an agent team'. Not for UI design patterns (use korean-design), bug hunting (use a code review) or a skill's own folder (use skill-refactoring)."
metadata:
  version: 1.1.0
---

# Design Patterns

An agent already knows the patterns. What it lacks is restraint and a shared vocabulary: left alone it adds
interfaces, factories and extra agents that nothing asked for. This skill uses the patterns for four things:

- **Deciding** whether a change needs a pattern, and which one
- **Instructing** with pattern names, so the request fixes the structure instead of leaving it to taste
- **Reviewing** a diff or an agent setup for patterns that are missing, misnamed or not earned
- **Recording** the decision, so the next session does not undo it

The default answer is **no pattern**. A pattern is a cost (more files, more indirection, more handoffs) paid
for a change you expect. Without evidence the change is coming, keep the simple code.

## Modes

| Mode | When | Output | Reference |
|---|---|---|---|
| **Design (code)** | Before a structural change: "which pattern", "make this easier to extend" | Decision, named structure, instruction for the implementing agent, ADR | [code-patterns.md](references/code-patterns.md) |
| **Review (code)** | A diff, branch or file exists: "is this over-engineered", "SOLID 위반 찾아줘", "클린코드 관점에서 봐줘" | Findings by severity, each with a smaller alternative | [code-patterns.md](references/code-patterns.md), then [readability.md](references/readability.md) |
| **Design (agents)** | Setting up an agent, subagents or a team: "에이전트 팀 구성해줘" | Roles with contracts, tool sets, flow, what stays a single agent | [agent-teams.md](references/agent-teams.md) |
| **Review (agents)** | Agent definitions, prompts or an orchestration script exist | Findings by severity, each with a smaller alternative | [agent-teams.md](references/agent-teams.md) |

Pick the mode from the request and say which one you are in. Read the reference for that mode before answering.

## Step 1 — Read what exists

Never judge from the description alone.

- **Code**: read the files the change touches and their callers. Count the real variants today (how many payment
  methods, how many export formats). Find where the variation is selected: one place, or the same `switch` in
  several files. Look at the tests: what do they have to fake?
- **Agents**: read the agent definitions, their tool lists, the prompts that hand work between them, and any
  orchestration script. Note what each agent receives and what it must return.
- For a review, read the diff and the code around it. `git diff`, `git diff <base>...HEAD`, or the files named.

## Step 2 — Three questions

Answer these in writing, with evidence from Step 1, before naming any pattern.

1. **What change do you expect?** State it concretely: "a third payment provider", "tax rules per country".
   "It might need to be flexible" is not a change.
2. **What is the evidence it is coming?** A ticket, a roadmap item, a second variant that already exists, the
   same edit made three times in git history. No evidence means the answer is: keep it simple, note the trigger.
3. **What is the smallest design that absorbs it?** Try in this order: leave it as is → extract a function →
   pass a function or value as a parameter → one interface with the variants behind it → a named pattern.
   Stop at the first one that works.

If question 2 has no answer, the decision is **Not now**. Record the trigger that would change it (Step 5).

## Step 3 — Choose and name

Use the selection tables in the reference. Then:

- Name the pattern and the **participants in this codebase**: which existing class or module plays which role.
  "Use Strategy" is not enough; "`DiscountPolicy` interface, `SeasonalDiscount` and `MemberDiscount` implement
  it, `Checkout` receives one in its constructor" is.
- State the cost you are accepting (new files, indirection, what gets harder).
- Where two patterns look alike, say which one and why by **intent**, not by shape. Adapter, Facade, Decorator
  and Proxy are all wrappers; Strategy and State have the same class diagram.
- Say what must **not** change: public signatures, behavior, tests that have to stay green.

## Step 4 — Instruct or review

**Instructing an implementing agent.** Write the request so the structure is fixed and checkable:

```text
Goal: add Toss as a third payment provider without editing Checkout.
Structure: Strategy. PaymentProvider interface (charge, refund). KakaoPay, NaverPay, Toss implement it.
           Selection stays in one place: createProvider(method) in payment/factory.ts (Simple Factory).
Keep: Checkout's public methods and every existing test.
Do not add: an abstract factory, a provider registry, config-driven loading.
Done when: the switch on payment method exists in exactly one file, and adding a provider touches
           one new file plus one line in createProvider.
```

The "Do not add" line matters as much as the structure. Name the over-builds you expect.

**After the agent returns, check the diff against the name.** A pattern name in a commit message proves nothing.
Verify the participants exist, the selection point is single, and nothing from "Do not add" appeared.

**Reviewing.** Report findings in this order, each with file and line, what the cost is, and the smaller design:

1. **Unearned structure** — a pattern or abstraction with no expected change behind it (red flags in the reference)
2. **Misnamed structure** — called one pattern, built as another, or the interface changed where it had to stay
3. **Missing structure** — the same conditional edited in several places, a class with several reasons to change,
   business logic bound to a concrete SDK
4. **Hidden dependencies** — globals and singletons reached from inside, state that survives between tests
5. **Readability** (code only) — names, mixed levels of abstraction, hidden side effects, swallowed errors, unreadable tests
   (cues and the rules left out on purpose in [readability.md](references/readability.md))

Give a verdict per finding: remove, simplify, keep, or add. Readability findings use the verdicts in
[readability.md](references/readability.md) instead. Do not rewrite code in a review unless asked.

## Step 5 — Record the decision (ADR)

For any decision that adds or deliberately withholds a pattern, write a short record. Put it where the repo keeps
decisions (`docs/adr/`, `documentations/`, or the PR description if there is no such place; ask once if unclear).

```markdown
# ADR-<n>: <decision in one line>

- Date: <YYYY-MM-DD>
- Status: accepted

## Context
<the expected change and the evidence for it; the variants that exist today>

## Decision
<the pattern and its participants in this codebase, or "keep the switch">

## Consequences
<what gets easier, what gets harder, what it costs to undo>

## Not now
<what was considered and left out, and the trigger that would bring it back>
```

The **Not now** section is what stops the next agent session from adding the abstraction you just declined.
Convert relative dates to absolute ones.

## Rules

- Count before you abstract. One variant is a value, two is a conditional, three with a fourth on the way is a
  candidate for a pattern.
- Prefer composition to inheritance, and a passed-in dependency to one reached for globally.
- A pattern does not fix a concurrency or data-integrity problem by itself. State models which transitions are
  allowed; two requests reading the same old state still both pass. That needs an atomic transition or an
  idempotency key.
- Follow the codebase's existing idiom. If it uses plain functions and modules, a function parameter is the
  Strategy; do not introduce class hierarchies to match a textbook diagram.
- When the right call is "no pattern", say so plainly and stop. That is a complete answer.
