---
description: Fix a QA bounce-back on an existing ticket — diagnose root cause, fix, keep it one ticket.
argument-hint: <TICKET-ID>
---

A previously-shipped ticket (`$ARGUMENTS`) came back from QA. Fix it **in place** so it
stays one ticket / one commit per repo / one metrics row. One exception to one commit: a
branch that is already pushed takes a new `fix(...)` commit in each QA round, on the user's
yes.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the earlier-run check on `fixer-planner.md`, the feature-memory read, the ticket and QA-comment fetch, the `test-report.md` findings read, read-only `git branch`, `git log` and `git status` reads, the read-only `git diff --stat` tier re-check and head sha reads, the fix-plan gate, the `approved` and `fix round:` lines in `fixer-planner.md`, the skip-path `repo-reviewer.md`, the memory-batch gate, the poster-batch gate, the checkpoint lines.
Dispatched in this flow: code questions → @serena-lookup, the Land memory draft → general-purpose (read-only), the session's own git changes → @git-operator (pipeline agents keep the git their charters give them), memory writes → @memory-writer, the closing comment → @poster. Anything not listed inline is a dispatch.

## Every dispatch
Set model and effort from its tier's one ladder row, and put the `Dispatched:` line, as the
`dispatch-weight` skill defines it, in its prompt, to be copied as its handoff's first line.
The `pass:` values of this flow:
- `fix N` — a specialist's QA fix. The first is `fix 1`; N counts that track's QA fix passes.
- `review-fix N` — a specialist's fix after `REQUEST CHANGES`, and the re-review of it.
- `re-plan N` — @fixer-planner revising its plan at the gate.
- `resume N` — a later run sending an agent again for new input.
- `continue N` — the rest of a part whose agent ran out of room.
- `initial` — every other dispatch.

## Sequence
1. **Load context.**
   - **Earlier run.** Where `handoffs/$ARGUMENTS/fixer-planner.md` exists, read it. With a
     `fix round: done` or `fix round: stopped` line it is history: this is a new round, and
     @fixer-planner writes a new plan over it. With `done` and no newer QA comment, test
     report or report from the user, say the round is finished and stop. With neither line
     the run is unfinished: do not
     diagnose again, keep its scenarios, branches, `approved` lines, open questions and any
     fix commit already made, and continue at the first step with no result (a track is done
     when its handoff is newer than the plan and green). A plan that holds only `## OPEN` or
     `HALTED` goes back to @fixer-planner with what is new (`pass: resume N`; ask first).
     Where a QA comment or test report is newer than an unfinished plan, ask whether this is
     the same round or a new one.
   - **Memory.** Read the `feature` memory `$ARGUMENTS` landed and the `gotcha` memories
     linked to it. An older `memory-writer.md` in the handoff folder names its id; else find
     it by topic. Keep its id and current text for Land. `@fixer-planner` reads what shipped;
     the session reads no code.
   - **Current refs.** For each candidate repo (those memory, the handoffs or the workspace
     `CLAUDE.md` name), read `git -C <repo> branch --show-current`, then dispatch
     `@git-operator` (tier `light`, the repo path, that branch as its expected starting
     branch, handoff folder `handoffs/$ARGUMENTS/`) with `git -C <repo> fetch origin`. A repo
     with no `origin` fails here: carry on. Any other failure → show it and ask.
   - **Onto the live ticket branch** — after the fetch, before any diagnosis, because
     @fixer-planner diagnoses what is checked out. A ticket branch (`git -C <repo> branch
     --list "$ARGUMENTS_*"`) is live while its tip is not on `origin/<main-branch>`:
     `git -C <repo> branch -r --contains <branch>` does not list `origin/<main-branch>`, and
     `git -C <repo> log origin/<main-branch> --fixed-strings --grep "<tip commit subject>"`
     finds nothing. With no `origin`, read `<main-branch>` in place of `origin/<main-branch>`,
     and drop the `-r`. Where a repo has a live branch and is on another one, check
     `git -C <repo> status --short`: dirty → STOP, show the files and ask. Clean → dispatch
     `@git-operator` (tier `light`, the repo path, expected starting branch the one it is on,
     handoff folder `handoffs/$ARGUMENTS/`) with `git -C <repo> checkout <branch>`. `blocked`
     or `failed` → STOP and say so. Never stash or discard. Two live branches → ask which. No
     live branch → leave the checkout as it is.
   - **The report.** Re-fetch the ticket + QA comments (read-only) for the reported failure.
     Where `<workspace>/.claude/test-runs/$ARGUMENTS/test-report.md` exists, read its
     `## Findings for the ticket` too (the report may not be on the ticket), and give
     @fixer-planner the path.
2. **@fixer-planner** — its own dispatch, at tier `heavy` (its starting tier) — using the
   `diagnose` skill, reproduce and root-cause the bug. **If it can't be reproduced or
   explained, STOP and ask the user for more info. Do not guess.** Write a fix plan with track
   allocation, and a tier per track classified with the `dispatch-weight` skill — a QA
   bounce-back is its own dispatch and gets its own classification, never the shipped
   ticket's.
   **Then STOP for the user's approval of the fix plan — this is the tier gate**, before any
   branch is set up or any fix is dispatched. Present from `fixer-planner.md` each repo's
   scenario (`A`, `A-pushed` or `B`), the red feedback-loop command, the ranked hypotheses,
   the origin classification, the tracks with their tiers and criteria, each track's `cause:`
   and every `needs-user:` question, the reviewer tier and the `final review: run | skip`
   proposal. A `deep` or `critical` tier needs an explicit yes.
   - **For an `A-pushed` repo, say it plainly and ask for a yes:** the branch is already
     pushed, and amending it would need a force-push, so the fix goes on as a new
     `fix(...)` commit on the same branch, an exception to one commit per branch; a plain push
     then updates the open MR/PR. On yes, write `approved extra commit: yes — <who/when>`
     into `fixer-planner.md`. On no, write `fix round: stopped — extra commit declined`,
     change nothing and STOP. The next step is theirs: merge the open MR/PR and run
     `/fix-ticket $ARGUMENTS` again, which puts the fix on a new branch, or fix it by hand.
   - The user approves, re-ranks the hypotheses, or corrects the origin or a scenario. A
     change sends @fixer-planner back to revise the plan and its tiers (`pass: re-plan N`; it
     is `heavy`, so ask first). Re-present only what changed.

   Write the result into `fixer-planner.md` as `approved tier:` lines and one
   `approved final review: run | skip` line.

   **Then the branch step.** For each repo the fix touches, read its current branch again, then
   dispatch `@git-operator` (tier `light`, the repo path, that branch as its expected starting
   branch, handoff folder `handoffs/$ARGUMENTS/`) with exactly this list:
   - `A`, `A-pushed`: `git -C <repo> checkout <branch>`.
   - `B`: `git -C <repo> fetch origin`, `git -C <repo> checkout <main-branch>`,
     `git -C <repo> pull --rebase origin <main-branch>`,
     `git -C <repo> checkout -b <TICKET-ID>_fix-<slug>`. A repo with no `origin` takes only
     the two checkouts. Where the fix branch already exists, the list is only its `checkout`.

   `blocked` or `failed` (a dirty tree, a conflict) → STOP, show the report and ask. Never
   stash or discard.
3. **Fix** — dispatch the responsible layer specialist(s), **each on its track's approved
   tier**, by /start-ticket's dispatch rule: set model and effort from the tier's one ladder
   row on every dispatch call, as the `dispatch-weight` skill defines it, and never `low`.
   A fresh bounce-back is classified fresh at the gate; a pin is a minimum. A track with no
   specialist follows that skill's `## No specialist — the fallback dispatch` section
   instead; a specialist that exists always wins. Every dispatch, re-dispatch included,
   carries the `Dispatched:` line and the `## Dispatch paragraph` of the `code-access` skill,
   pasted with its `<live tools>` slot filled. Write a **failing test that reproduces the bug
   first** (`tdd` skill), then make it pass. A fix that does not go green is never re-run
   silently: ask, then step that agent up one tier only with consent.

   Each specialist's prompt says this is a QA fix and `fixer-planner.md` is its plan:
   `planner.md` and other older plans are ignored. It names the repo path, the expected
   branch, the scenario and that scenario's commit rule (step 4). The fallback dispatch gets
   the same: `fixer-planner.md` where that section says `planner.md`, and step 4's commit rule.
4. **Commit by the repo's scenario.**
   - `A` — the fix amends the existing branch commit (amend-as-you-go). No `fix: address QA`
     follow-up commit.
   - `A-pushed` — one new `fix(...)` commit on top, with the message in `fixer-planner.md`.
     While it is unpushed, every later pass amends it. A pushed commit is never amended.
   - `B` — one `fix(...)` commit on the new branch, amended by later passes.
5. **Review** — always. One @repo-reviewer per touched repo in parallel, then
   @release-reviewer as the judge only if `approved final review: run`, both dispatched by
   you, as /start-ticket step 6, including its ask-before-repeat rules and its single writer
   of `repo-reviewer.md` when the judge is skipped. Each reviewer's prompt, the judge's
   included, says this is a QA fix: `fixer-planner.md` stands in place of `planner.md`, older
   plans are ignored, the whole branch is judged against the QA report, and it names the
   repo's scenario.
6. **Land** — as `/start-ticket` step 7, Draft → Gate → Write → Push → Closing comment,
   with no memory server skipping the first three. Both batch files are written anew, so no
   older `approved:` line carries over.
   - **Draft.** Give the drafter the feature memory id and current text from step 1. It drafts
     one `update: <id>` entry to that memory (root cause + fix; only the changed fields, word
     for word), never a second feature memory, plus a `new` `gotcha` for any trap found in
     code outside the diff, each with `links: [<id>]`. Where step 1 found no feature memory,
     it drafts one `new` `feature` entry instead.
   - **Gate.** Show each entry's exact text; the user approves, edits or vetoes it. On yes,
     add the line `approved: yes — <who/when>` to `memory-batch.md`. No yes → nothing
     written.
   - **Write.** `@memory-writer` writes them, with `handoffs/$ARGUMENTS/` as its handoff
     folder.
   - **Push.** `@git-operator` pushes where allowlisted, with `handoffs/$ARGUMENTS/` as its
     handoff folder and the fix branch as its expected starting branch:
     `git -C <repo> push -u origin <branch>` for each repo the fix touched. Never a force; on
     `A-pushed` it updates the open MR/PR. The user merges.
   - **Closing comment.** One `comment` item for the ticket in
     `handoffs/$ARGUMENTS/poster-batch.md`: what was fixed, the branch and new head sha per
     repo. On a local-markdown tracker the item names the ticket's file path. Show the exact
     text; on yes, add the line `approved: yes — <who/when>` to the file. `@poster` posts it
     from that file, with `handoffs/$ARGUMENTS/` as its handoff folder. No yes → nothing
     posted. The batch carries no `close` item: the ticket closes through the MR/PR's closing
     line, or by hand where there is none, never here. **A chart make** (the re-fetched ticket
     has the type label `make` or `make:<layer>`) takes `Ref:` and no closing line. Where that
     ticket is still open, say here and in step 7 that `/charting` on this ticket records and
     closes it. Where it is already closed, it needs nothing: here and in step 7, ask for no
     close.

   Then add the line `fix round: done — <date>` to `fixer-planner.md`.
7. **Say what they do now** — end with the `next-steps` block: each branch and its **new** head
   sha, and by scenario — `A`: the commit was **amended**, so there is no new commit to look
   for; `A-pushed`: a new `fix(...)` commit, and the push updates the open MR/PR, so they
   do not open a second one; `B`: a new branch, so they open a new MR/PR. Then the MR/PR
   description to paste, with its closing line kept; where the tracker has no closing line,
   the ticket is theirs to close. Then `/test-ticket $ARGUMENTS` to re-prove the criterion
   that bounced, in a fresh session. Where the allowlist did not permit the push, say the
   work is local and unpushed and give the one line to add.

## Guardrails
Same as /start-ticket: `@git-operator` pushes the branch where allowlisted but never merge,
tracker read-only except the one closing comment of Land (`@poster`, after the user
approves its text), one commit per repo (except each approved extra `fix(...)` commit on a
pushed branch), never a force-push, no AI-infra files committed.
