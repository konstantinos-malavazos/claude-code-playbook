---
description: End-to-end staging integration test — produce the real event, reconcile the result, bank/reuse a test recipe.
argument-hint: <TICKET-ID>
---

Prove `$ARGUMENTS` works against **staging** by producing the real domain event and
reconciling the resulting row/state. Also **learn the produce recipe** so future tests
of the same scenario reuse it.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the earlier-run check, the test-plan gate, the `## Run status` and `approved tier:` lines in `test-plan.md`, relaying the stale-memory line, the recipe-memory gate, the findings-comment gate, the `## After the run` lines in `test-report.md`, the memory query and the ticket read that check an unreported write, the checkpoint lines.
Dispatched in this flow: code questions → @serena-lookup, memory writes → @memory-writer, tracker writes → @poster. Anything not listed inline is a dispatch.

## Sequence
Every dispatch sets model and effort from its tier's one ladder row in the `dispatch-weight`
skill, never `low`, and carries the `Dispatched:` line, to be copied as its handoff's first
line. The `pass:` values of this flow, each `N` counted from 1:
- `continue N` — the round after a `## DATA REQUEST`, and the rest of a part whose agent ran
  out of room.
- `re-plan N` — @test-planner changing an existing plan.
- `resume N` — an agent sent again by a later run, or @tester given a poll it handed back.
- `fix N` — a recipe retry after a wrong step.
- `initial` — every other dispatch.

**Earlier run — check this first.**

**Pending gates, before the plan's status.** Where
`<workspace>/.claude/test-runs/$ARGUMENTS/test-report.md` exists, a gate of step 4 is pending
when `## After the run` holds no line for it and the report calls for it: the recipe gate on a
`COMPLETE` report, the findings gate on a report that names a bug. Run each pending gate as
step 4 says, on that report and the files beside it: no tester dispatch, nothing produced. If
a gate asked the user something, end as step 5 says for that report, and go on below only when
they ask for another run.

Then, where `test-plan.md` exists beside it, read its `## Run status`.
- `approved-ready-to-run` → ask: run this plan as it is, or change it? Say that running it as
  it is skips the planner's recipe fingerprint check, and that an earlier run may already
  have produced events. Name the approved tier; a second tester run is a repeat, so this is
  also its ask. **Run it** → go straight to step 3. **Change it** → that is a fresh step 2:
  @test-planner (`pass: re-plan N`), then a new approval, and the tester's prompt says the
  plan changed, so it runs every AC.
- `awaiting-approval` → show the plan and ask for approval as step 2 does. No new analysis.
- No plan, or a `HALTED` one → start at step 1.

1. **@ticket-analyzer** (tier `trivial`, its pin) restates the acceptance criteria, then
   **@context-gatherer** in test mode (tier `standard`, which writes
   `context-gatherer-test.md`) finds the produce path and the verify store. If the gatherer's
   `## Stale memories` section is not `none`, relay its warning line to the user verbatim and
   carry on; a stale memory does not stop the flow.
2. **@test-planner** — tier `standard`; `heavy` only with a depth reason, and a `heavy`
   planner asks first. It turns the criteria into the checklist, names the domain event each
   one needs, and for each `(scenario × event)`:
   - **Memory-first**: query for an existing recipe (memory type `recipe`).
     - **HIT** → re-pull the source (e.g. the acceptance-test flow) and **diff the stored
       fingerprint**. Unchanged → reuse. Changed → mark stale, re-derive, and draft an
       `update:` entry for it.
     - **MISS** → trace the produce path once (which message / API call, in what order,
       for that scenario) + the verify target, and **draft a PROVISIONAL recipe** as a `new`
       entry (confidence ~0.6, `validated: pending`) with a flow fingerprint.
     - The planner writes every entry into `<workspace>/.claude/test-runs/<TICKET-ID>/memory-batch.md`
       and writes no memory: nothing is banked until step 4.
   - Write the staging test plan (produce steps + reconciliation queries + pass/fail) and
     STOP for approval. **This STOP is the tier gate:** the user approves the tester's tier
     with the plan. On their yes **you** set `## Run status: approved-ready-to-run` in
     `test-plan.md` and write the tier under it, as an `approved tier:` line
     (`approved tier: tester — <tier> (<model>/<effort>)`). @tester halts without both.
   - Where @test-planner ends with `## DATA REQUEST` instead of a plan, you dispatch
     @context-gatherer in test mode (tier `standard`, `pass: continue 1`) for that one
     question, telling it to add the answer to `context-gatherer-test.md`, then
     @test-planner again (same tier, `pass: continue 1`). A second request counts 2. Neither
     is a repeat: no ask unless the tier is `deep`, `critical` or above the approved one.
3. **@tester** — on approval, at its approved tier, run it on **staging** — or **against
   local** on a project that has no staging tier. A dispatch above the approved tier, or any
   `deep` or `critical` one, asks first. **No silent repeat:** a tester re-run, a poll handed
   back and re-dispatched, or a recipe retry after a wrong step each ask the user first,
   showing why and the proposed tier. A tester that only ran out of room is not a repeat:
   the rest goes to a fresh one at the same tier without asking (`pass: continue N`).
   - **produce** the real event (the one allowed write path),
   - **reconcile** — poll the DB/store until the correctly-shaped row/state lands, with a
     timeout + stability check,
   - assign PASS / FAIL / INCONCLUSIVE per AC,
   - **mark the recipe** in `memory-batch.md` — flip it to `validated: <date>` with higher
     confidence, or fix a wrong step; never silently leave a wrong recipe validated. The
     tester holds no memory write tool,
   - write `## Findings for the ticket` into `test-report.md`: per bug, how it was found,
     the reproduce steps, expected and actual.
4. **`@tester` writes `test-report.md`** to `<workspace>/.claude/test-runs/<TICKET-ID>/` as
   part of step 3; the session reads only its report. Two gates follow, each on the exact
   text, each after the run — nothing is written to memory or the tracker before the user's yes.
   With no report from this run (step 5, first branch), skip both; a pending gate from an
   earlier run is the *Earlier run* check's.
   **Each settled gate leaves a line** under `## After the run`, at the end of
   `test-report.md`. You add it; a new run's report starts without one. No line → the gate is
   still pending.
   1. **Recipe-memory gate.** Offered only when the report's `## Run status` is `COMPLETE`
      (`PASS`, `FAIL` or `MIXED`) and `memory-batch.md` holds an entry; a `PARTIAL`,
      `HALTED` or crashed run banks nothing, and you say so. No memory server → skip it and
      say `memory skipped: no memory server`.
      An `approved:` line already in `memory-batch.md` → an earlier session had the yes, and
      the writer may have run. First query memory for each entry (a `new` one by its title, an
      `update:` one by its id). One already stored in these words counts as written: its id goes
      on the recipe's line in `test-plan.md` and it leaves the file. Then remove the
      `approved:` line and gate what is left.
      Show the user the file's exact text; they approve, edit or veto each entry (write
      edits into the file, delete a vetoed entry). No yes → nothing written. On a yes, add the line
      `approved: yes — <who/when>` to the file and dispatch `@memory-writer` (tier `light`,
      with the `Dispatched:` line) with the file's path and `<workspace>/.claude/test-runs/<TICKET-ID>/`
      as its handoff folder. It writes the entries word for word, once, and returns their ids.
      Then put each id on its recipe's line in `test-plan.md`, and remove the written entries
      and the `approved:` line from `memory-batch.md`, so a later run cannot write them twice.
      Its line, on a `COMPLETE` report: `recipe gate: written <ids>`, `declined` or `nothing to
      bank`. No line while an entry still awaits an answer or a write, or memory was skipped.
   2. **Findings-comment gate.** Only when the report's `## Findings for the ticket` names
      at least one bug: copy that section word for word into
      `<workspace>/.claude/test-runs/<TICKET-ID>/poster-batch.md` as one item — intent
      `comment`, target `$ARGUMENTS`, the exact text. Where the file already holds this text
      under an `approved:` line, the poster may have run: read the ticket's comments first, and
      post nothing where the text is there. Otherwise write the file anew, so no older
      `approved:` line carries over; on a local-markdown tracker the item names the ticket's
      file path. Show it; on a yes, add the line
      `approved: yes — <who/when>` to the file and dispatch `@poster` (tier `light`, with the
      `Dispatched:` line) with that file and `<workspace>/.claude/test-runs/<TICKET-ID>/` as its
      handoff folder. No yes → nothing posted. A clean pass, with no bug, posts nothing: no
      batch is written and the ticket gets no comment. The batch never carries a `close`
      item.
      Its line, where a bug is named: `findings gate: posted <id or url>` once the comment is on
      the ticket, `declined` on a no, or `by hand` once you have shown them unposted text to
      post themselves.
5. **Say what they do now** — end with the `next-steps` block. This run's `## Run status`
   and AC verdicts pick the branch; take the first that fits:
   - **No report from this run** — the tester stopped or crashed before writing one
     (`test-report.md` is missing, or older than the dispatch). Show what it returned and say
     that events may already have been produced. Nothing is banked or posted. Fixing the
     cause is theirs; then `/test-ticket $ARGUMENTS`.
   - **FAIL** — any AC is FAIL, whatever the run status, or `## Findings for the ticket`
     names a bug → `/fix-ticket $ARGUMENTS`, in a fresh session, because the fix is its own
     unit. Posted or not, name where the findings are:
     `<workspace>/.claude/test-runs/$ARGUMENTS/test-report.md`, section
     `## Findings for the ticket`, which `/fix-ticket` reads. Say whether the findings
     comment was posted.
   - **`HALTED — missing tools`** — name what is missing; nothing was produced. Adding it is
     theirs; then `/test-ticket $ARGUMENTS`.
   - **`PARTIAL — n/m AC done`** — name the ACs left, and the poll the tester handed back
     where it did. A run that crashed after producing shows up here too: name the events under
     `## Produced events`. Nothing is banked. `/test-ticket $ARGUMENTS` asks, then runs only
     what is left.
   - **INCONCLUSIVE** (`COMPLETE — MIXED`) — **not** FAIL, so the next step differs. Name
     what stopped the run — the environment, the recipe, a missing seam — say that fixing it
     is theirs, and that `/test-ticket $ARGUMENTS` re-runs once it is. Never send an
     INCONCLUSIVE to `/fix-ticket`.
   - **PASS** (`COMPLETE — PASS`) — the report's full path and the recipe banked or confirmed
     (or skipped, and why); whether every acceptance criterion is now proven, which is what
     makes the ticket closeable, and that closing it is theirs. Nothing to commit: this flow
     writes a report, and on a yes a memory entry, not code. Next command: none, this one is
     over.

## Guardrails
Production forbidden. Read-first. **Staging where there is one; local where there is not.**
What does not change is that the event is produced **for real** and the resulting row is
**reconciled**. That is the whole value of the flow. Asserting against a mock proves the
mock works. Producing the event is the ONLY allowed write path; every other write-class
action needs explicit approval. Never re-dispatch the tester or a poll without asking.
Memory and tracker writes go only through `@memory-writer` and `@poster`, after the user's
yes on the exact text. No agent in this flow writes either directly.
This flow changes no code. Its review is the user's yes on each memory entry and on the
findings comment, and `@poster`'s read-back of what it posted.
