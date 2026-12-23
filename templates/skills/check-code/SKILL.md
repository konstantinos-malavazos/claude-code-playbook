---
name: check-code
description: >-
  Pre-flight for any dispatch that reads, searches or changes code: bring Serena up on the
  right project (or check the repo's own server on route C), record the memory server's
  status, pick an agent type that has the tools, and write the Environment block the agent's
  prompt carries (Serena-only code access, memory first on code search when a memory server
  is installed). Loaded by orchestrator mode before every code dispatch; also use it when
  about to hand code work to any agent. Triggers on "check-code", "code dispatch", "set up
  Serena for the agent".
---

# Check code — pre-flight for code dispatches

A **code dispatch** is any task that reads, searches or changes code. Run the **short check**
before **every** code dispatch. On routes A/B that is one `get_current_config`. On route C it
is the tool-list check. Do the full setup below only when the check shows the wrong project or
no server.

## 1. Environment setup

Only Serena's setup tools are used here, never its code reads. Load them with ToolSearch if
they are deferred.

**Routes A and B — one Serena server for every project:**

1. **Serena up?** get_current_config → is Serena reachable, and is the active project the
   one the task targets?
2. **Not active, or the wrong project** → activate_project with the project's path. Not yet
   onboarded → run onboarding. Read initial_instructions once per session.

**Route C — one Serena server per repo**, with tools named `mcp__serena-<key>__*`, where
`<key>` is the repo's key (the `code-access` skill, *Route C*):

1. **Skip activation.** Each server serves exactly one repo, so there is nothing to
   activate.
2. **Check that the repo's own find_symbol tool is listed** —
   `mcp__serena-<key>__find_symbol` for the repo the task targets.
3. **Absent** → the server is not running. Start it yourself with the start command from
   `code-access` *Route C*, adding `--edit` when the dispatch changes code — this is plumbing
   the session may run; an agent never does. Then check the tool list again. Still absent (the
   session may need its MCP connection refreshed) → tell the user and stop.

**Either route:**

- **Serena unreachable or erroring** → STOP and tell the user. Never dispatch code work
  without Serena; never downgrade it to grep or text edits.
- **Memory server (Forgetful by default)** — only if one is installed: note whether its tools
  are connected (the harness lists failed connections). Do not query it here — just record
  the status.

## 2. Agent type

- The agent type **must have the Serena tools** — check its tool list.
- Prefer a layer specialist the adapt-to-stack skill generated for the repo. Otherwise
  `context-gatherer` for a ticket's sweep, or the harness types `general-purpose` and
  `Explore`. A sweep with no ticket goes to `general-purpose`, read-only.
- `serena-lookup` for a pure symbol lookup, where prior memory adds nothing.

## 3. What the prompt carries

Add this to the agent's prompt:

```
Environment:
  Serena: active project = <name> at <path> — already activated (route C: the repo's own
          mcp__serena-<key>__* tools); use ONLY Serena to read, search and edit code
          (find_symbol, find_referencing_symbols, get_symbols_overview, replace_symbol_body,
          insert_*_symbol, replace_content, get_diagnostics_for_file…).
          If a Serena call errors: report it and stop — no grep/Edit fallback.
  Memory: <up | down>   (only when a memory server is installed) — when up, query it for
          prior context on the topic BEFORE the code search and cite what it returned; when
          down, say so in the report and go on.
```

…followed by the Dispatch paragraph of the `code-access` skill.
