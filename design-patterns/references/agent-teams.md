# Agents: roles, teams and orchestration

Read this for the agent modes. It carries SOLID and the patterns over to agents by analogy: an agent is an
object, its **role contract** (what it receives and what it must return) is its interface, and an orchestrator is
the client. The analogy is a design aid, not a standard. Where it stops helping, drop it.

One difference decides most questions: **splitting agents costs far more than splitting classes.** Every handoff
loses context, spends tokens, and adds a place where a mistake comes back stated confidently. So the three
questions in the skill apply with more force, and the default answer is one agent with a few skills.

## When a second agent is earned

Add an agent only for one of these:

- **Independent work in parallel** — pieces that do not need each other's results
- **Isolation on purpose** — a reviewer or verifier that must not share the author's context or assumptions
- **Context protection** — a search or read that would flood the main context, where only the conclusion matters
- **Different permissions** — a step that needs tools or access the rest should not have

Not reasons: "it is a different kind of task", "roles make it organized", "a specialist will be better". A skill
or a section of the prompt covers those.

## SOLID for one agent

| Principle | For an agent | Cue that it is violated |
|---|---|---|
| **SRP** | One agent, one reason to change | Its prompt holds research rules, writing style and review criteria; editing one breaks another |
| **OCP** | Adding a role should not mean rewriting the orchestrator | Every new agent requires editing the orchestrator's long prompt in several places; use a routing table |
| **LSP** | Anything that fills a role honors its contract | Swapping in a cheaper model or another agent changes the output shape and the caller breaks |
| **ISP** | Give each agent only the tools it needs | A reviewer holds write and shell tools; a researcher can post to Slack |
| **DIP** | The orchestrator depends on the role contract, not on one agent's quirks | The orchestrator parses one agent's free-form prose; a changed prompt breaks the pipeline |

Write the contract down for each role: **input** (goal, context, constraints, done criteria) and **output**
(a schema or fixed sections, including how it reports failure and what it did not verify).

## Patterns for teams

| Pattern | In an agent system | Watch for |
|---|---|---|
| **Simple Factory** | One place decides which agent or model handles a task type (a routing table) | Routing logic repeated in several prompts |
| **Builder** | Assemble every brief from the same named parts: goal, context, constraints, what is ruled out, done criteria | Briefs written ad hoc; a missing part is invisible |
| **Prototype** | Fork: the new agent starts from a copy of the current context | Forking a long context when a short brief would do |
| **Singleton** | One shared state file, notepad or memory | Many writers. Keep one writer and many readers, or it becomes a hidden global |
| **Facade** | The user calls one orchestrator or skill; the agents behind it are hidden | A facade that only forwards to a single agent |
| **Adapter** | A wrapper turns a tool's or agent's output into the shape the caller expects (an MCP server, a parsing step) | Adapters stacked on adapters |
| **Proxy** | An approval gate or permission hook in front of a risky action | A proxy that always approves |
| **Decorator** | Wrap a role with verification, logging or retry while keeping its contract | Decorators that change the output shape |
| **Composite** | A team is called the same way as a single agent; teams nest | Depth. Each level multiplies cost and loses context |
| **Strategy** | Same role, swappable approach or model tier chosen by the caller | Tier chosen by habit instead of by task size |
| **State** | Named phases with allowed transitions: plan → execute → review → verify | "Done" reachable without review; phases that exist only in a prompt and are not enforced |
| **Observer** | Hooks and notifications fire when work finishes or needs an answer | Agents that notify each other in a loop |
| **Visitor** | Run several review dimensions (correctness, security, performance) over the same artifact | Dimensions that overlap and report the same finding three times |

## Workflow shapes

Name the flow with the common agent workflow vocabulary first. It answers who decides the next step; the
patterns above then say how the parts are built.

| Shape | Who decides the next step | Fits when |
|---|---|---|
| **Prompt chaining** | Fixed in advance: A → B → C | The steps are known and simple |
| **Routing** | A classifier picks one handler | Inputs fall into distinct kinds (this is the Simple Factory above) |
| **Parallelization** | Fixed in advance, run at once | Subtasks are independent and known before the run |
| **Orchestrator–workers** | A central agent splits the work during the run | The subtasks cannot be listed until the work is under way |
| **Evaluator–optimizer** | An evaluator's feedback, in a loop | There is a clear check (tests, a rubric) and revising helps |

Subtasks known up front means parallelization; decided mid-run means an orchestrator. Pick the simplest shape
that fits: a chain before a router, a router before an orchestrator.

Whatever the shape:

- **Author and reviewer are two contexts, never one.** The reviewer gets the artifact and the requirements, not
  the author's reasoning.
- **Every loop has a stop condition**: an iteration limit and a stated exit, enforced by the runtime, not by the
  prompt alone.
- **The tool list and its schemas are the real permission boundary.** A model can only request a tool call; the
  runtime executes it. What an agent may do is decided by the tools it is given, so narrow those before writing
  rules into the prompt.
- **Failures come back as explicit messages**, with a fixed shape the caller can act on.
- One agent with several skills is the right answer more often than a team.

## Red flags

Report each of these as a finding, with the smaller setup.

- An agent whose job never varies and needs no judgment: that is a script or a function
- An agent that exists only to pass a message along
- Two agents that always run in sequence and share everything: merge them
- Agents calling each other with no stated stop condition
- A shared file that several agents write
- The orchestrator re-doing work it delegated, or trusting a report without reading the result
- Briefs that say "based on the above" instead of carrying the context the receiver lacks
- A handoff with no done criteria, or an output with no fixed shape
- Roles named after job titles with overlapping duties
- The same instruction copied into every agent's prompt instead of living in one owned place
- No one responsible for verification, or the author approving its own work in the same context

## Designing a team: output

Give the user this, and nothing more elaborate:

1. **What stays a single agent**, and why
2. **Roles** — for each: one-line purpose, the reason it is separate (from the list above), input, output shape,
   tools, model tier
3. **Flow** — phases, what moves between them, the condition for each transition, where a human approves
4. **Shared state** — what it is, who writes it, who reads it
5. **Cost and failure** — rough number of agent runs per task, and what happens when one fails or returns nothing
6. **Not now** — roles considered and left out, with the trigger that would add them

Keep the tool lists and write access as narrow as the role allows, and state which steps are outward-facing or
hard to reverse so they sit behind a gate.
