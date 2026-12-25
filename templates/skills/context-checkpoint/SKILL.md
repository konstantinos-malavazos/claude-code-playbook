---
name: context-checkpoint
description: >-
  Measure how full this session's context window is, after each dispatch returns (at most
  once per step) and at a flow's named gates, and recommend a handoff
  when it is past the threshold. Runs occupancy.py against this session's own transcript,
  logs every check, and never blocks: a failed check reads as unmeasured. Run by the orchestrator
  in every flow and in orchestrator mode. Triggers on "context checkpoint", "is the session full".
---

# Context checkpoint

A long run fills the session's context, and a full context answers worse
without saying so. After each return, and at each gate, the flow measures how full it is, from the session's own
transcript, and on a recommendation it writes a handoff and stops there, so the rest of the
run starts fresh.

**The script measures; it never acts.** It prints one line and logs one row. Whether to
write the handoff is yours, by the rule below, and ending or clearing the session is the
user's.

## Run it

```bash
python3 ~/.claude/skills/context-checkpoint/occupancy.py \
  --scratchpad "<scratchpad path>" \
  --gate <slug> --ticket <TICKET-ID> \
  --log-dir "<workspace>/.claude/handoffs"
```

- **`--scratchpad`** is the scratchpad directory your system prompt names, copied whole.
- **The transcript** is this session's own, found by the session id the shell carries in
  `CLAUDE_CODE_SESSION_ID`; without it, by a `<slug>/<session-id>/scratchpad` path. The script
  reads only that file: never a newest file, never a subagent's transcript.
- **`--gate`** is the slug the gate line names: `plan-approval`, `alignment`,
  `review-verdict` or `review-fix`; `after-<step-slug>` for the check after a dispatch
  returns. The slug is free text; the script only logs it.
- **`--ticket`** is optional outside a ticket.
- **`--window <tokens>`**, when you know this session's context window. Without it the
  script reads the env `PLAYBOOK_CONTEXT_WINDOW`, and without that it assumes 1,000,000.
- **Interpreter:** `python3`; where that is not found, `python`.
- **No shell to run it in** → skip the check and say so once.

On a 200K-window session, set `PLAYBOOK_CONTEXT_WINDOW=200000` (for example under `env` in `~/.claude/settings.json`), or the checkpoint never fires.

## Read the line

It prints exactly one line:

```
occupancy=<int> pct=<n.n> limit=<int> threshold=<int> verdict=continue|recommend-handoff|unmeasured
```

`limit` is the window it used and `threshold` is in tokens. Do not restate the threshold as
a number anywhere: the script owns it, and a second copy drifts.

| Verdict | You |
|---|---|
| `continue` | carry on with the gate as the flow says |
| `recommend-handoff` | write the gate handoff below, tell the user, and **stop at this gate** |
| `unmeasured` | carry on as for `continue`, and tell the user once that the check did not measure, with the reason it printed to stderr |

A measurement failure prints `verdict=unmeasured` and exits 0. Do not retry it and do not
measure some other way: a failed check is a missed checkpoint, never a blocked flow.

## On `recommend-handoff`

1. **Invoke the `handoff` skill** for its gate-checkpoint case. Outside a ticket, use the
   `handoff` skill's normal case. The file is
   `<workspace>/.claude/handoffs/<TICKET-ID>/manual_handoffs/<gate>-<utc>.md`, with `<utc>` as
   `YYYYMMDDTHHMMSSZ`, and its first line is exactly
   `Resume: ticket=<TICKET-ID> gate=<gate> next=<re-entry step>`, followed by one
   `Branch: repo=<key> sha=<short sha> ahead=<n>` line per repo the ticket branched.
2. **Tell the user** the session is past the checkpoint, name the file, and give the command
   that picks this run up in a fresh session:

   | The run | Command |
   |---|---|
   | `/start-ticket`, `/resume-ticket` | `/resume-ticket <TICKET-ID>` |
   | `/fix-ticket` | `/fix-ticket <TICKET-ID>` |
   | `/test-ticket` | `/test-ticket <TICKET-ID>` |
   | `/build-chart-ticket`, `/resume-massive` | `/resume-massive <KEY>#<NN>`, or `/resume-massive <KEY>` with no ticket mid-way |
   | `/start-massive` | `/start-massive <TICKET-ID>`, or `/resume-massive <TICKET-ID>` once the map and its tickets have posted |
   | `/charting` | `/charting <NN>`, or `/charting` with no ticket mid-way |
   | `/garden-memory apply` | `/garden-memory apply <YYYY-MM-DD>` |
   | `/feeling-lucky`, `/feeling-very-lucky`, `/bootstrap`, an `/adopt` setup run | the same command again |
   | any other run | none: say to open a fresh session and read that file |

   Only `/resume-ticket` reads the checkpoint file by itself. After any other command, tell
   the user to give it the file's path.
3. **Stop at the gate, or before the next dispatch.** Do not dispatch the next stage.

**Never clear, compact or end the session yourself.** The handoff makes a fresh start
possible; taking it is the user's decision.

## Rules

- **At most once per step or gate.** Parallel returns in one step get one check, after the
  last. A gate the run passes again — a second review-fix pass is a new gate — gets its own
  check.
- **Never act on the line without running the script.** An estimate of your own context is
  the guess this skill exists to replace.
