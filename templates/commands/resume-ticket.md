---
description: Reopen an in-flight ticket across sessions; if it had deferred decisions, collect answers and re-enter in delta mode.
argument-hint: <TICKET-ID>
---

Resume `$ARGUMENTS`. Its handoff files may still be there, or you may have deleted
them; handoffs are never a durable store. Rehydrate from what is left. Don't redo finished work.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the `open-questions.md` read, the ticket re-fetch, the answer interview and gates, the poster-batch gate, the answers and `approved tier:` lines, the route C server start, the metrics ledger row, the checkpoint lines.
Dispatched in this flow: the status digest → general-purpose (read-only), code questions → @serena-lookup, the session's own git changes → @git-operator (pipeline agents keep the git their charters give them), memory writes → @memory-writer, tracker writes → @poster. Anything not listed inline is a dispatch.

## Sequence
1. **Rehydrate** — two moves, and the session reads nothing else in the folder.
   - **Read `<workspace>/.claude/handoffs/$ARGUMENTS/open-questions.md` yourself**, and only
     that file: step 3 needs it word for word. If it exists, the ticket is mid-flight.
     Re-fetch the ticket, read-only, whether or not the file exists.
   - **Dispatch ONE status digest, always**, whatever the folder holds: a `general-purpose`
     agent, tier `light`, which runs without asking. Its brief carries the ticket's title and
     topic, and the `Dispatched:` line (`pass: initial`), copied as the digest's first line.
     Limits: "Read-only: edit no file, run no git change, write no memory. Write only
     `<workspace>/.claude/handoffs/$ARGUMENTS/resume-digest.md`." The brief asks for:
     1. **The folder.** List it with sizes and times. Read the root
        handoff file `<workspace>/.claude/handoffs/handoff-$ARGUMENTS.md` where it exists;
        where it and the folder disagree, it wins. Say whether `planner.md` exists, and whether
        `fixer-planner.md` does. Read `planner.md`'s `approved tier:` and
        `approved final review:` lines, or report that the lines are absent.
     2. **The checkpoint.** If `manual_handoffs/` exists, read its newest file by the
        `<utc>` in the name and parse the first line,
        `Resume: ticket=<TICKET-ID> gate=<gate> next=<re-entry step>`. Then check the gate
        against the disk, over work-product files only: `ticket-analyzer.md`,
        `context-gatherer.md`, `planner.md`, `fixer-planner.md`, `slice-spec.md`,
        `slice-board.md`, each implementation track's handoff, `aligner.md`, `integrator.md`,
        `integration-tester.md`, `repo-reviewer.md`, and the files under `slices/`,
        `repo-gatherers/` and `repo-reviewers/`. Excluded: `resume-digest.md`,
        `open-questions.md`, `*-batch.md`, `git-operator.md`, `poster.md`,
        `memory-writer.md` and `manual_handoffs/`. A counted file written after that
        `<utc>`, or a branch commit after it, means the run went past the gate.
     3. **The branches.** The repos are the ones `planner.md` names; without it, the ones the
        workspace `CLAUDE.md` lists, or else the one you are in. For each, report its current
        branch (`git -C <repo> branch --show-current`), whether its tree is clean
        (`git -C <repo> status --short`), and its ticket branch
        (`git -C <repo> branch --list "$ARGUMENTS_*"`); of several (slice branches), the
        one furthest ahead of `origin/<main-branch>`. `<main-branch>` is in the repo's
        `CLAUDE.md`, or in the workspace `CLAUDE.md`'s table.
        Then, for each `Branch: repo=<key> sha=<short sha> ahead=<n>` line of the checkpoint,
        compare it with `git -C <repo> log -1 --format=%h <branch>` and
        `git -C <repo> rev-list --count origin/<main-branch>..<branch>`, `<branch>` being
        that repo's ticket branch. Where the repo or the branch cannot be found, report the
        line as unchecked. A checkpoint with no `Branch:` line predates this check, so the
        time test is all there is.
     4. **The stubs.** For each repo with a ticket branch, run
        `git -C <repo> grep -nwE "$ARGUMENTS Q[0-9]+" <branch>`, without checking the branch
        out. Where that branch is checked out, also run
        `git -C <repo> grep -nwE --untracked "$ARGUMENTS Q[0-9]+"`, which covers uncommitted
        files. This code search does not use Serena (`code-access` escape 2: a non-symbol
        string); say so in the digest. List, with its file:line, each `Q<n>` that is missing
        from `open-questions.md`, or marked answered there while its stub is still in the
        code.
     5. **Memory.** Where `planner.md` exists, skip this and say
        `memory skipped: planner.md present`. Otherwise query memory by the ticket's topic,
        never by its id, and keep at most 5 hits: title, id and one line each. With no
        memory server, say `memory skipped: no memory server`.
     6. Write `resume-digest.md`, conclusion first, at most 30 lines: the step reached,
        each track done or not, any verdict, what is open, the next step, and the results
        of 2-5. Return the 8-line report, with any mismatch from 2 or 3 in `open:`.

   Work from the digest: its report, and `resume-digest.md` where the report points to it.
   - **`fixer-planner.md` there → a QA fix run. Check this before everything below,** even
     where a `planner.md` is there too. STOP: dispatch nothing else and change nothing, and end
     with the `next-steps` block naming `/fix-ticket $ARGUMENTS`, which picks that run up.
   - **A mismatch stops the run.** The checkpoint's gate disagrees with the disk, or a
     branch moved after the checkpoint: show the user both, and STOP until they name the
     resume point. The checkpoint is a snapshot, not the truth. Never re-enter at a gate the
     disk has already passed.
   - **No `planner.md`** → STOP and ask, showing what the digest found. Never re-plan or
     implement without a plan. Offer to plan here through `/start-ticket $ARGUMENTS`, keeping
     the ticket branch and `open-questions.md`. On a yes, a repo that has a ticket branch is
     put on it as below, and the planner's brief says that branch exists, so it cuts none; a
     repo with none gets one from the planner as usual. The brief also names
     `open-questions.md`, whose `Q<n>` numbers stand.
   - **Every repo goes on its ticket branch before any agent reads or changes its code.** For
     a repo on another branch: where its tree is dirty, STOP, show the files and ask; never
     stash or discard. Where it is clean, dispatch one `@git-operator` (tier `light`, the
     repo path, expected starting branch the one it is on, handoff folder
     `handoffs/$ARGUMENTS/`) with `git -C <repo> checkout <branch>`. A repo with no ticket
     branch, or a `blocked` return, stops and asks. No implementation agent ever works on the
     main branch.
   - **`planner.md` there, but no tier lines** → the gate never approved tiers. Run the tier
     gate (the `grilling` skill, as `/start-ticket` step 4) and write the `approved tier:`
     lines before any implementation dispatch, after a plain resume (step 2) too.
   - Each stub the digest listed is open work: step 3 asks about it by its `Q<n>` and
     file:line. A stale file must not hide a question.
2. **Plain resume?** Only where `open-questions.md` has nothing open, or is not there, AND the
   digest listed no stub: summarise where things stand, from the digest, and STOP — hand
   control back to the user. **Handing control back is not a next step**, so
   end with the `next-steps` block: the branch, its sha and what is already done; the decision
   or the piece of work that is theirs; and the concrete re-entry point — the `next=` step of
   a gate checkpoint where step 1 found one, the next layer in the chain with its approved
   tier (the tier gate first where it has none), or review (per-repo reviewers, then the judge
   where `approved final review: run`, as `/start-ticket` step 6) and land where the code is
   finished. Its **Next command** is `none — say continue here`: no command re-enters the
   chain at a step. This session, since it is already rehydrated.
3. **Deferred decisions pending?** Ask the user whether the open questions now have
   answers (from a tracker comment / a spec page / typed here / still open). Collect what
   you can, read-only. Partial answers are fine. **Write each answer into
   `open-questions.md` before the next dispatch**: against its `Q<n>`, status `answered`,
   with its source. A stub with no entry gets one under its own number, `open` until
   answered.
4. **Delta mode** — re-enter the pipeline for only what changed. Every brief of this step
   names `open-questions.md`. Every dispatch carries the `Dispatched:` line: the gatherers,
   SPEC mode and an implementation agent that goes again for what changed take `pass: resume N`, the
   planner's RE-PLAN takes `pass: re-plan N`, each counted from 1. This is new input, not a
   repeat: a `standard` or lower re-run goes without asking, and a `heavy` one outside the
   approved tiers asks first.
   - On route C, before the first of these dispatches, start the servers for every repo in
     `planner.md` with `bash ~/.claude/serena/serena-up.sh <key...>` (session plumbing —
     `check-code`, route C),
   - **@context-gatherer** resume-delta, tier `standard` (explore only what the new answers or changed code
     scope — never a full re-sweep); if its `## Stale memories` section is not `none`,
     relay its warning line to the user verbatim and carry on,
   - if that delta brief lists `## Missing repo coverage` — a repo the delta reaches that no
     baseline brief covers — start those servers too on route C, then dispatch one
     **@repo-gatherer** (tier `trivial`) per listed repo, **all in one
     message**, each → `repo-gatherers/<key>.md`, its prompt carrying the repo's key, its
     path and what in the delta reaches it. Then **@context-gatherer** in **stitch
     mode** joins them into `context-gatherer.md`. One round only: what is still missing stays
     `[UNVERIFIED]` for the planner to raise. Relay the stitched brief's `## Stale memories`
     the same way,
   - **@planner** RE-PLAN, tier `heavy`, so ask first (lift placeholders, promote parked
     slices, surface new questions, re-classify the tiers it re-allocates). Its brief says the
     ticket branch exists, so it cuts none; a repo the re-plan adds has none, so it cuts one
     there. Promoted slices re-enter at `/start-ticket` step 5: **@planner** in SPEC mode
     first (tier `heavy`, so ask first), then the board gate, and only the promoted slices
     run,
   - a fresh **grilling** round for anything still open; tiers that changed are re-approved
     in it and written back as `approved tier:` lines.
   Loop until nothing's open, then end with the `next-steps` block naming the re-entry point
   the loop reached: back into the chain for the placeholders it lifted, or straight to review
   and land where nothing changed the code. Its **Next command** is `none — say continue
   here`. This session — the delta is in context. Back in
   the chain, every dispatch follows `/start-ticket`'s dispatch rule — the ladder from the
   `dispatch-weight` skill, the approved tiers, ask-before-repeat, the `## Dispatch
   paragraph` of the `code-access` skill, and the fallback dispatch where a track has no
   dedicated agent. A resume after a failed pass is where the step-up is asked.
5. Merge metrics into the existing ledger row (don't create a new one).
6. **Closing comment.** A run that reaches Land posts its closing comment there (`/start-ticket`
   step 7, sub-step 5, *Closing comment*). A ticket whose work ends in this session without
   reaching Land (the user closes it by hand, or drops it) gets the same draft → show →
   `@poster` batch: draft one `comment` item for the ticket into
   `handoffs/$ARGUMENTS/poster-batch.md` — what shipped, the branch and head sha per repo —
   and show the exact text. On a local-markdown tracker the item names the ticket's file
   path. On yes, add the line `approved: yes — <who/when>` to the file and
   dispatch `@poster` (tier `light`) with that file and `handoffs/$ARGUMENTS/` as its handoff
   folder. No yes → nothing posted. The comment never closes the ticket. Where the tracker has
   a closing line (GitHub today), the merge of the MR/PR carrying it does; elsewhere the
   ticket stays open, and the hand-back tells the user to close it. The batch holds that one
   comment and no `close` item, unless the user explicitly asks for one at the gate.
   **A chart make** (the re-fetched ticket has the type label `make` or `make:<layer>`) takes
   `Ref:` on every tracker, so the merge does not close it. Wherever this step or
   `/start-ticket` steps 7 and 8 say the merge closes the ticket, say instead that `/charting`
   on this ticket records and closes it. Where that ticket is already closed, ask for no close.

## Guardrails
Never redo already-approved work. Tracker read-only, except the closing comment of step 6,
which `@poster` posts word for word after the user approves its exact text.
`@git-operator` pushes the branch where allowlisted (tier `light`, handoff folder
`handoffs/$ARGUMENTS/`, the branch as its expected starting branch, and
`git -C <repo> push -u origin <branch>` for each repo); never merge. The session runs no git
change, writes no memory and posts nothing to the tracker: `@git-operator`, `@memory-writer`
and `@poster` do, with the exact commands or the approved text.
