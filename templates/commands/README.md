# Slash-command templates

Copy into `~/.claude/commands/`. Each file becomes `/<filename>`.

> **Custom commands have been merged into skills.** `~/.claude/commands/deploy.md` and
> `~/.claude/skills/deploy/SKILL.md` both produce `/deploy` and behave the same way, and
> `commands/` files keep working. This directory is a supported shape, not a deprecated
> one. But the skill shape is the one that grows: a directory for supporting files, and the
> [frontmatter fields](../skills/README.md) that control who may invoke it. **If a command
> and a skill share a name, the skill wins.** Move a command here into `skills/` the moment
> it needs bundled files or invocation control. Leave it here while it is just a prompt.

## Anatomy of a command

```markdown
---
description: One line shown in the command list.
argument-hint: <TICKET-ID>        # optional — hints the expected argument
---

<the prompt the model runs when you type the command. Use $ARGUMENTS (or $1, $2…) to
reference what the user typed after the command.>
```

Because commands are skills, **the whole skill frontmatter set is available here too** —
`disable-model-invocation`, `allowed-tools`, `model`, `context: fork` and the rest. The two
fields above are simply the two these templates need. See the
[skills README](../skills/README.md) for the full table.

A command is just a saved prompt — usually one that **orchestrates agents in order**.
The orchestrator (the main session) dispatches each agent, waits for its handoff file,
and moves to the next.

Every command opens with **step 0**: it loads the `orchestrator-mode` skill for the run and lists what the session does inline. Everything else is a dispatch: the session's own git changes go to `@git-operator` (pipeline agents keep the git their charters give them), memory writes to `@memory-writer`, tracker writes to `@poster`. Where a flow posts to the ticket, it shows you the exact text first and `@poster` posts it only on your yes. `/start-ticket` and `/fix-ticket` end with one closing comment that describes what was done and never closes the ticket. Where the tracker has a closing line (GitHub today, `Closes #<id>`), the merge of the pull request carrying it does; elsewhere the ticket stays open and you close it by hand. `/test-ticket` posts nothing on a clean pass, only a findings comment when a test found a bug. `/resume-ticket` always starts from one status digest, whatever the handoff folder holds.

**Background work is the other model, and it does not wait.** Where a command dispatches an
agent and carries on, **whoever spawned it owns checking on it** — at each multiple of its
stated expectation. The harness notifies you when a background agent finishes and never
while it is silent, so a stuck one and a working one read identically until you look, and
nothing in this repo looks for you. Report what the check found rather than extending the
wait. **The command owns all backgrounding**: a dispatched subagent does not background its
own runs. When a subagent hands the run back to its parent, the command runs it — in the
foreground, in chunks that fit under the tool's maximum, or in the background with its
expectation stated and checked as above. A hand-back after the tool stopped a run names
what the subagent stopped; re-run it only once none of that is still running. Every such dispatch also states a persona, by the rule in the
[agents README](../agents/README.md) — the same three answers, in the same order — and a
tier, which sets its model and effort from one row of the ladder in the
[`dispatch-weight`](../skills/dispatch-weight/SKILL.md) skill.

## The set

| Command | Orchestrates | solo | team |
|---|---|---|---|
| `start-ticket` | the full pipeline (analyzer → gatherer → planner → grilling → specialists → review) | ✓ | ✓ |
| `fix-ticket` | QA bounce-back → diagnose → fix → amend; an already pushed branch gets a new `fix(...)` commit, a merged one a new branch | ✓ | ✓ |
| `test-ticket` | E2E staging test + bank/reuse a test recipe | ✓ | ✓ |
| `resume-ticket` | reopen an in-flight ticket across sessions (delta mode); posts a closing comment, on your yes, when the work ends there | ✓ | ✓ |
| `end-of-day` | daily memory nomination | ✓ | ✓ |
| `garden-memory` | periodic memory hygiene | ✓ | ✓ |
| `start-massive` | chart a foggy effort into a map of small tickets, then stop | — | ✓ |
| `resume-massive` | walk that map, one ticket per session; owns the three endings | — | ✓ |
| `build-chart-ticket` | implement one `make:<layer>` ticket off a map | — | ✓ |
| `feeling-lucky` | walk a **stage 2** map unattended; stop at a guess you cannot take back | ✓ | — |
| `feeling-very-lucky` | the same walk; stop only when the map or the budget does | ✓ | — |

`end-of-day` and `garden-memory` are the two flows that exist only for memory, and they do not
overlap. `end-of-day` nominates what today settled. `garden-memory` keeps what is already
there healthy. The ticket flows write their own memory as part of landing, through `@memory-writer`, after you approve the text.

The three `*-massive` templates are one flow and only work together — see
[03-massive-tickets.md](../../docs/team/03-massive-tickets.md). They need a tracker adapter
and the skills and agents listed in [setup](../../docs/shared/03-setup.md), the `charting`
skill among them; `build-chart-ticket` also uses the layer specialists `/adapt-to-stack`
generates, and falls back where a layer has none.

**They are team-only, and the `charting` skill they run is not.** What the three add over
`/charting` is a chart folder for an effort spanning several repos, a dispatch to the layer
specialists, and a per-repo closing review. That is scale, and a ticket somebody else wrote.
Charting a codebase that already exists needs none of that: solo, you run `/charting` against
your own repo and hand each make to `/start-ticket`. The skill stays `✓ ✓` in
[`skills/README.md`](../skills/README.md) for exactly that reason.

The two `feeling-*` templates drive **solo stage 2 charting** unattended. They do **not**
drive the `*-massive` flow above, and nothing in them grants anything on it. The columns now
draw that distinction twice, since the two sets sit in opposite ones.

They are solo-only for a reason no flag can change: they dispatch
[`decision-steward`](../agents/README.md), which stands in for the person whose decision it
is. That is only defensible when that person is the one who typed the command. For the same
reason they ask a **max tier at launch**: they cannot ask mid-run, so the launch answer is
the only tier approval the walk has, and anything above it halts.

**Any adapter drives them, but a shared tracker does not.** A night of unattended comments
and closes is the largest batch of tracker writes this playbook produces, and guardrail 2
still asks before writing where others can see. On GitHub they also compute the frontier from
the [whole-graph GraphQL call](../trackers/github.md) rather than the REST summary. The REST
summary lags a close and would let a walk call a live map finished. See
[08-feeling-lucky.md](../../docs/solo/08-feeling-lucky.md).

The **solo** / **team** columns say which entrance needs each template. A `—` means the
template exists but that entrance must not install it.

Add `/close-ticket` and `/confirm-deployment` from the same pattern when you need them.
