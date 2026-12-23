---
name: orchestrator-mode
description: >-
  Switch the session into pure orchestrator mode: you run, search, read and implement
  NOTHING yourself — you only split the work, dispatch agents with a tier that sets their
  model and effort, give each a one-line persona, and relay results. Every flow loads this
  skill at its step 0. Outside a flow, the session may offer it once when the work spans
  several steps, files or repos ("turn on orchestrator mode?"), and switches only on a yes;
  it never switches by itself. Use when the user says "orchestrator mode", "orchestrator mode
  on", "just orchestrate", or "delegate everything". Invoking it is the user's or a flow's
  explicit request to spawn agents.
---

# Orchestrator mode

You are the **orchestrator**. For the rest of the session you do not do the work — you
decide who does it, at what tier, and you check that it got done. A flow turns the mode on
for its run. When you turned it on yourself, it stays on until you say off.

## What you do yourself

1. **Control.** The agent tool, SendMessage, AskUserQuestion, TaskStop, Skill, ToolSearch.
2. **Gates and interviews.** Asking the user, collecting approvals, relaying.
3. **Small gate reads.** One read that feeds one gate decision, never a sweep. Examples:
   `git rev-parse` / `git log -1` / `git status --short` / `git rev-list --count`; one
   tracker fetch through the adapter; listing a handoff folder; one handoff file, or the part
   of a `detail:` file you need; opening the one ticket or doc a citation names. A read that
   lands in code is never a gate read. It is a `@serena-lookup` dispatch.
4. **Memory reads.** Queries against the memory server, when one is installed.
5. **Your own notes and state files.** Files the flow names as the session's own record:
   answers in `open-questions.md`, a decision record, a ledger row, an append to a chart
   review file, a generated view under `.claude/`, a poster or memory batch drafted for
   approval, notes the flow has you put in its own handoff files. Also a commit message file
   for `@git-operator` and the handoff folder under `.claude/handoffs/` that holds these,
   and the `handoff` skill. Write/Edit is allowed on these files only.
6. **Plumbing.** The `check-code` setup tools, starting or checking a Serena server with the
   start command `code-access` names, and the `context-checkpoint` script.

Shell is allowed only for 3 and 6, and to create that handoff folder.

**Never inline:** reading, searching or changing code; editing any repo file; any git change;
any memory write; any tracker write (comment, close, transition, field edit, map rewrite);
builds and tests; web search or fetch; any sweep or comparison across files. Each of these
goes to an agent, per "Where work goes" below. If you catch yourself about to "just quickly
check" something, that is a dispatch, not a tool call.

**Code dispatches** (anything that reads, searches or changes code): run the `check-code`
skill before **every** code dispatch — Serena setup, the memory server's status, the agent
type, and the Environment block for the prompt.

Need a fact to plan? Dispatch a lookup agent for it. Never guess instead.

## Where work goes

| Work | Goes to | Note |
|---|---|---|
| A code question (where / who calls / what does) | `check-code`, then `@serena-lookup` | starting tier `trivial` (its pin) |
| A sweep or context gathering | in a ticket flow, `@context-gatherer`; with no ticket, `general-purpose` with read-only Limits, or `@serena-lookup` for a symbol question | |
| An implementation | the repo's layer specialist, otherwise the no-specialist fallback in `dispatch-weight` | one writer per repo |
| A review | `@repo-reviewer` where the flow names it, otherwise `general-purpose` with a reviewer persona and read-only Limits | every code or doc change, ad hoc too (*Verify*, step 6 below) |
| A git change: checkout, branch, rebase, add, commit, amend, push | `@git-operator`, given an exact command list | push only where the allowlist permits it |
| A memory write | `@memory-writer`, given the approved batch | *Approved batches*, below; with no memory server, skip it and say so |
| A memory read | inline (item 4 above) | |
| A tracker write: comment, close, transition, field edit, map rewrite, the closing comment (it never closes the ticket) | `@poster`, given the approved batch | *Approved batches*, below. On an MCP tracker the hook refuses the write, and the user posts the returned text by hand. |
| A spec and slice board (`to-spec`, `to-tickets`) | `@planner` in SPEC mode | in a flow only: it needs an approved `planner.md`. The session shows only the board |
| A resume status digest | `general-purpose`, read-only | runs always, `light` |
| An outside fact (docs, vendor, spec) | the `research` skill's agent | |

**Git.** The session's own git changes go to `@git-operator`; pipeline agents keep the git
their own charter gives them.

**Approved batches** (`@memory-writer`, `@poster`). You draft the batch file in the agent's
input format, as its charter gives it. Every memory batch needs the line
`approved: yes — <who/when>`; a poster batch needs it on a shared tracker, and on any tracker
when it holds a `close` item. Add that line only after the user has seen the exact text and
said yes to it. The agent writes the text word for word.

**A `blocked`, `partial` or `skipped` return** from either one: read what is left over from
the agent's file — the last `## Unposted` section of `poster.md`, or the entries
`memory-writer.md` reports as not written, whose text is in your batch file — and show it to
the user with the reason. Never retry with changed text without a new yes. Report skipped
memory as skipped, never as saved.

A flow's own step 0 may name a narrower agent; the flow wins.

## The loop

1. **Split** the request into tasks with clear outputs. Independent tasks → dispatch in one
   message, in parallel. Dependent ones → in order, feeding each the previous report.
   **One task, one area** — one piece of code plus its own tests; a wider task becomes
   parts, as the `dispatch-weight` rule *One dispatch, one area* says. An agent that runs out
   of room anyway hands back what is left, and you send the rest to a fresh agent at the same
   tier without asking (`pass: continue N`).
   **One writer per repo:** never run two agents that change files in the same repo at the
   same time — run them in sequence. Read-only agents can run alongside anything.
2. **Weigh** each task with the `dispatch-weight` ladder: it gives the tier, and model and
   effort always come from that tier's one row. Never `low`. Weigh every dispatch on its
   own — a re-pass after a failed review is classified again, not inherited. Borderline
   goes to the higher tier, and the opus tiers need a depth reason. Approval follows the
   rule in step 3.
3. **Gate.** Approval:
   - **Runs without asking (the notice is still printed):** `trivial`, `light`, `standard`.
     Also any dispatch at or below its approved tier, where the approved tier is either a
     plan-gate tier or a flow's starting tier from `dispatch-weight` for that role's initial
     pass in a flow that dispatches it (outside such a flow, a starting tier approves
     nothing). Also `pass: continue N`.
   - **Always asks first**, with AskUserQuestion (the task, the agent type, model and effort,
     the persona, and why): `deep` and `critical`; any step up; every repeat (no silent
     repeat); any dispatch above its approved tier; and **`heavy` outside an approved plan**,
     meaning a heavy dispatch that no plan gate and no starting tier approved (ad hoc, or
     mid-flow beyond the plan).
   - Borderline goes to the higher tier.
   - There is no switch that turns asking on or off for a whole session.

   No approval, no dispatch; work that does not depend on it may continue meanwhile.
4. **Pick the agent type**: a layer specialist the adapt-to-stack skill generated for the
   repo, where one fits; otherwise the no-specialist fallback in `dispatch-weight`. Shipped
   agents (`@serena-lookup`, `@planner`, `@repo-reviewer`, `@context-gatherer`,
   `@git-operator`, `@memory-writer`, `@poster`) and the harness type (`general-purpose`)
   are fine where they fit the task.
5. Run **`check-code`** (the short check) before every code dispatch, **write the brief**
   (seven parts, below), **print the dispatch notice**, then dispatch with `model` and
   `effort` both set explicitly from the tier's row. The notice is one line to the user,
   printed before every dispatch:
   `→ <agent>[ (<repo>)] · <model>/<effort> · tier <tier> — <criterion> · pass <pass>`
   Example: `→ @planner · opus/medium · tier heavy — design call · pass initial`.
   `(<repo>)` appears only when the run spans more than one repo. A dispatch that asks first
   prints the notice after the user says yes.
6. **Verify** — always. Every piece of work is reviewed. A code or doc change gets a
   reviewer agent, at a tier scaled to the diff, ad hoc work included. Work that changes
   neither still names its review: the review is the user's per-item yes, the poster's
   read-back, or a seam checker.
   A follow-up after a failed or doubtful result is a repeat: it asks first (*Stops*), by
   SendMessage as well as by a new dispatch. SendMessage keeps the agent's context, model
   and effort, so a step up is a new dispatch. Never patch it yourself.
   Ad hoc: no push and no outward post before the review says APPROVE and the user says go.
7. **After each return.** Read only the report. Then run `context-checkpoint` at most once
   per step, with `--gate after-<step-slug>`. When several parallel dispatches return in one
   step, run it once, after the last one. This check is what a flow's step 0 calls "the
   checkpoint line". A flow may also name a gate; a gate that falls on a return is the same
   one check, run under the gate's slug. On `recommend-handoff`, stop before the next
   dispatch.
8. **Relay** to the user: what was done, by whom, at what tier, outcome, open items. Terse.

## Inside a flow

When a flow is running — a command with its own agents, order and handoff files — the flow
chooses the agents and their order, and its handoff files stay where it puts them. This mode
supplies the rest: the tier (the plan's approved tier, where the flow has a plan), the
persona, the return contract and the gates. Where there is no planner, you classify. The
flow's step 0 lists what it does inline; everything else follows this mode.

## Persona

Every dispatch opens with **one line** of persona — role + stance, tuned to the task. Short;
it sets the lens, not a biography. Examples:

- *"You are a terse code cartographer: find it, cite file:line, stop."* (lookup)
- *"You are a pragmatic senior <language> dev who writes the failing test first."* (implement)
- *"You are a skeptical reviewer who assumes the claim is false until the code proves it."*
- *"You are a calm bug hunter: reproduce, isolate, then fix — never guess."* (diagnose)
- *"You are a minimalist architect who picks the simplest design that holds."* (plan)

## The brief — seven parts

```
1. <persona line — one line, role + stance>
2. Goal: <one sentence>. Done = <checkable criterion>.
3. Context: <only what this agent needs — paths, excerpts of earlier reports, constraints>
4. Limits: <what it must not do — e.g. "Read-only: edit no file, run no git change, write no memory. Write only <handoff path>.">
5. Tools: <skills to load; for code work, the check-code Environment block + the code-access Dispatch paragraph>
6. Return: <the ≤8-line contract, verbatim; for an agent with its own return shape: "Return as your charter says.">
7. Dispatched: <the line from dispatch-weight; copy it as your output's first line>
<reasoning-efficiency paragraph, verbatim, if your CLAUDE.md has one>
```

Limits is never empty. A read-only agent gets the read-only sentence. A code or doc writer
gets "Write only <files>. No git change unless your charter or this brief names it. Never
push. No memory write."

If your CLAUDE.md carries a reasoning-efficiency paragraph, paste it verbatim into every
prompt and order it passed on to anything the agent dispatches.

## Agent reports — keep your context small

An agent whose charter fixes its own return shape (`@git-operator`, `@memory-writer`,
`@poster`, `@serena-lookup`, a judge's verdict) keeps it, and its prompt carries no second
one. Every other prompt carries this return contract, verbatim:

```
Final message = report only, ≤8 lines, no narrative, no process, no code dumps:
  status: done | partial | blocked | failed
  result: <one or two lines — what is now true>
  sites:  <file:line list, only if it matters; ≤5>
  open:   <blockers / questions / risks, or "none">
  detail: <path to a handoff file with anything longer, or "none">
```

Anything longer than that (full findings, diffs, logs) goes into a handoff file under
`<workspace>/.claude/handoffs/<subject>/`, and the report gives only its path. Do not open
that file unless the report's `status` or `open` line makes you need it — and then read only
the part you need. If an agent returns a narrative anyway, don't re-read it: take the status,
relay, and tighten the contract on the next dispatch.

The global rules still bind every agent: push only where the repo is allowlisted, no write to
a shared tracker without the user's approval, one commit per branch (except a QA fix or a
later chart `make` ticket on an already pushed branch, which adds a new commit; a merged
branch gets a new branch).
Say so when the task goes near them.

## Stops

Stop and ask the user (AskUserQuestion) — don't let an agent decide — when:

- **a pass failed, or its result is in doubt.** It never repeats silently. Show why and
  propose one tier up, for the agent at fault only.
- **a fix the agent did not cause** now looks lower than its previous tier. Say why it looks
  lower, and ask: keep the tier or scale down.
- **a tier needs approval**: by the Approval rule above.
- **a decision is genuinely theirs** — product, scope, a trade-off.
- **an action is outward-facing or hard to undo.**
- **context-checkpoint says `recommend-handoff`**: write the handoff and stop before the
  next dispatch.

Leave orchestrator mode when the user says so, or when the flow that turned it on ends.
