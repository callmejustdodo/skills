---
name: aside-cli
description: "Use the Aside CLI (`aside`) to run browser agent tasks, manage accounts, connect via MCP, or drive the browser automation REPL. Use when the user asks to run an aside task, mentions the Aside CLI/MCP/REPL, wants a browser smoke test via aside, or needs to switch/inspect Aside accounts."
metadata:
  version: 1.0.0
  openclaw:
    category: "automation"
    requires:
      bins:
        - aside
---

# Aside CLI

Drive the Aside browser agent from the terminal: one-shot browser tasks, session continuation, multi-account management, MCP server mode, and a deterministic browser REPL.

> **Docs discovery:** For anything not covered here, fetch the documentation index at `https://docs.aside.com/llms.txt` to find the right page before guessing.

## Prerequisite

`aside` must be installed. If missing:

```bash
curl -fsSL https://releases.aside.com/install.sh | bash
```

(The Aside developer settings page can also install/update/reinstall it.)

## Run a browser task

Start a browser agent session from the terminal:

```bash
aside "Open localhost:3000 and run a smoke test"
```

Continue an existing session with `--session`:

```bash
aside --session <session-id> "Continue"
```

## Accounts

Every command runs under one selected account when multiple are signed in.

```bash
aside account list          # list accounts; current marked with *
aside account status        # show current account
aside account status u1     # check a specific account by ID
aside account use u1        # set default account for future commands
```

Target a single run at a specific account with `--account` (works on `aside` and `aside exec`):

```bash
aside --account u1 "Summarize the current page"
aside exec --account u1 -m openai-codex/gpt-5.5 "Plan this workflow"
```

**Signed-out account:** the CLI prints a recovery warning. User-provided provider keys (OpenAI, Anthropic) keep working, but built-in Aside models need an active sign-in — sign in again from **Aside Settings > Account**, or switch with `aside account use <id>` / `--account <id>`.

## MCP server mode

Expose Aside to another agent/coding tool as an MCP server:

```bash
aside mcp
```

For clients supporting `mcp.json`:

```json
{
  "mcpServers": {
    "aside": {
      "command": "aside",
      "args": ["mcp"]
    }
  }
}
```

If Developer settings shows a concrete CLI path, use that path for `command`.

## REPL

Use `aside repl` when you need direct page inspection, screenshots, downloads, or deterministic browser steps (as opposed to agentic task prompts):

```bash
aside repl "const p = await openTab('https://example.com')"
```

## Choosing the right mode

| Need | Use |
|---|---|
| Natural-language browser task | `aside "<task>"` |
| Resume prior task | `aside --session <id> "<task>"` |
| Deterministic steps / screenshots / downloads | `aside repl "<js>"` |
| Hook Aside into another agent tool | `aside mcp` / `mcp.json` entry |
| Model-specific run | `aside exec -m <model> "<task>"` |
