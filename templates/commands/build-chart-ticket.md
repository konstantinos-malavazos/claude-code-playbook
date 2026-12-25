---
description: Implement ONE make ticket from a chart - context delta → planner → tier approval → the single layer specialist the label names → review of this ticket. Guards hard on "claimed and open" and fails loudly. Stops and hands the question back if the planner meets a real decision. Writes nothing to the map and never closes the ticket.
argument-hint: <KEY>#<NN>
---

# Build Chart Ticket — $ARGUMENTS

`$ARGUMENTS` is `<KEY>#<NN>`: the map's folder and the ticket's number. Everything below
reads the chart folder for `<KEY>`.

**`<TICKET-ID>` below is the map's own key**, unless `map.md`'s Notes carry a
`Development ticket:` line, which wins. It is what the branch and the commit carry, and what
the agents below take as their argument.

This is the implementation stage of the massive flow. `/resume-massive` normally calls it.
You can call it by hand, but the guards do not relax when you do.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the tracker adapter read, the guard reads (the ticket, each blocker's file, `map.md`, the `context.md` stamp), the chart's `reviews/<repo>.md`, writing `ticket-analyzer.md`, the git gate reads (current branch, branch exists, branch on origin, branch merged, head sha, `diff --stat`), each repo's main branch name in its `CLAUDE.md`, the route C server start, the tier gate, the `approved tier:` and `approved final review:` lines, lookup answers and the asked commit message in `planner.md`, the `approved extra commit:` lines in `ticket-analyzer.md`, the skip-path `repo-reviewer.md`, the append to the chart's `reviews/<repo>.md`, the push check on the map's open make tickets, the drafted resolution comment, the checkpoint lines.
Dispatched in this flow: code questions → @serena-lookup, context → @context-gatherer, the plan → @planner, implementation → the specialist or its fallback, review → @repo-reviewer and @release-reviewer, the session's own git changes → @git-operator (pipeline agents keep the git their charters give them). Anything not listed inline is a dispatch.

**Read your tracker adapter first.** It says what these tickets are on disk. The `charting`
skill is not needed here: charting decided; this executes.

**In the chart this command writes two things only: `context.md` (step 3's refresh) and
`reviews/<repo>.md` (step 6). Never `map.md`, never a ticket. It writes nothing to the
development ticket.** Not a comment, not a close, not a new ticket. The caller owns every one
of those. Where the adapter puts the chart on a shared tracker, a write there is visible to
everyone.

## Every dispatch
Set model and effort from its tier's one ladder row, and put the `Dispatched:` line, as the
`dispatch-weight` skill defines it, in its prompt, to be copied as its handoff's first line.
Paste the `## Dispatch paragraph` of the `code-access` skill, with its `<live tools>` slot
filled, into every dispatch of an agent that reads or changes code, a re-dispatch included.
The `pass:` values of this flow, each `N` counted from 1:
- `review-fix N` — a specialist's fix after `REQUEST CHANGES`, and the re-review of it.
- `fix N` — a specialist sent again after a red or incomplete pass.
- `re-plan N` — @planner revising its plan at the tier gate.
- `resume N` — a later run of this ticket sending an agent again, after a stop.
- `continue N` — the rest of a part whose agent ran out of room.
- `initial` — every other dispatch.

## Guards — fail loudly, never work around

Stop with a plain sentence if any of these is false. Do **not** fix them on the way past.

| Check | Fail how |
|---|---|
| the chart folder exists | no such map. `/start-massive <KEY>` charts one |
| ticket `<NN>` exists | no ticket `<NN>` on this map |
| `Type:` is a `make:<layer>` | this is a `<type>` ticket, not a make. `research` runs AFK, `grilling` and `task` need the human. All three belong to `/resume-massive` |
| exactly one `make:` type | a ticket needing two layers was mis-typed at chart time. Say which two, and stop. The map should split it |
| `State: open` | already resolved. Reopen it deliberately or pick another |
| `Claim:` is not `—` | **unclaimed.** `/resume-massive` claims before it dispatches; a hand-run needs a claim first |
| every number in `Blocked by:` is **`resolved` on disk** | still blocked by `<NN> — <title>`. Read each blocker's file; never trust the line |

**Check them in that order.** `Type:` is intrinsic to the ticket and `Claim:` is transient,
so an unclaimed `grilling` should be refused as *not a make* — the answer that tells the
caller something — rather than as *unclaimed*, which they could fix and still be wrong.

**The `Claim:` guard is what makes this command safe to dispatch**, now that it carries no
`disable-model-invocation`. A run nobody asked for lands on a ticket nobody claimed, and
stops here. Never relax it to *claim it yourself and carry on*. That is the guard.

A failed guard ends in step 8's stop report, with the table's plain sentence as the reason.

## 1. Read the brief — it already exists

There is **no `@ticket-analyzer` here.** The ticket file and the map are the brief; nothing
needs fetching from outside the chart.

1. The ticket — the `## Question` *and* the `## Comments`. A comment may carry a decision
   made after the ticket was written.
2. `map.md` — the **Destination** (what this ticket serves) and the **Notes** (the domain,
   the skills to consult, the contested terms, each repo's final commit message).
3. `context.md`'s staleness stamp only. The agents read `context.md` itself by its path.
4. `reviews/<repo>.md`, where one exists — whether an earlier run of this ticket left a
   `## <KEY>#<NN>` section, with the `Review base:` line and any `approved extra commit:` line
   under it. Those lines, or ones kept in `ticket-analyzer.md` (below), are **the repo's review
   base** and its **yes to an extra commit**. Both count only while the repo still has the map's
   branch, not merged (step 2).

**Then write `<workspace>/.claude/handoffs/<TICKET-ID>/ticket-analyzer.md` yourself.** The
gatherer, the planner and the reviewers read it, and without it they judge the development
ticket instead of this one.

```
# <TICKET-ID> — chart ticket <KEY>#<NN>
## Summary
<the ticket's title>
## Acceptance criteria (verbatim)
<the ticket's ## Question, word for word>
## Comments
<the ticket's ## Comments, or none>
## Review base
<filled in step 5>
## Extra commit
<filled at the tier gate, for a repo whose branch is on origin>
```

If the file already there names this same `<KEY>#<NN>`, keep its `## Review base` and
`## Extra commit` lines. Every ticket on the map shares this folder, so any other file already
in it may be another ticket's.

## 2. The branch — before any agent reads the code

Each repo has one branch for the whole map, shared by every ticket that touches it.
**`<branch>`** is the one `git -C <repo> branch --list "<TICKET-ID>_*"` prints that is not
merged. Where there is none, the branch is not cut yet, and `<branch>` is `<TICKET-ID>_<slug>`,
the slug being the map's Destination in a few kebab-case words, with `-2`, `-3` and so on added
where that name is taken. Two or more not merged → ask which. `<main-branch>` is read from the
repo's `CLAUDE.md`.

**Merged** means the branch was pushed and its work is on the main branch. Pushed:
`git -C <repo> branch -r --list origin/<branch>` prints it, or `git -C <repo> branch -vv` shows
its upstream `gone`. On the main branch:
`git -C <repo> log --oneline origin/<main-branch>..<branch>` prints nothing, or
`git -C <repo> log <branch>..origin/<main-branch> --fixed-strings --grep "<tip commit subject>"`
prints a commit. A merged branch is left as it is and never built on again: the ticket gets a
fresh one.

For every repo the map's Notes give a commit message for, read
`git -C <repo> branch --show-current`, then dispatch `@git-operator` (tier `light`) with the
repo path, that branch as its expected starting branch, the handoff folder
`handoffs/<TICKET-ID>/`, and `git -C <repo> fetch origin`. Judge *merged* after that. Then
dispatch `@git-operator` a second time, with the same fields (the current branch read again) and
the one list that fits:
- **The branch is there, not on origin, and step 1 found no review base for the repo:**
  `git -C <repo> checkout <branch>`,
  `git -C <repo> rebase origin/<main-branch>`. **Rebase, never merge.** Days pass between
  children.
- **The branch is there, and is on origin** (`git -C <repo> branch -r --list origin/<branch>`
  prints it) **or step 1 found a review base for the repo:**
  `git -C <repo> checkout <branch>`. No rebase.
- **Not cut yet:** `git -C <repo> checkout <main-branch>`,
  `git -C <repo> pull --rebase origin <main-branch>`. The planner cuts it in step 4.
- **A repo with no `origin`** takes no fetch, and only the `checkout`.

`blocked` or `failed` (a dirty tree, a conflict) → **stop, show the report and ask.** Never
auto-stash, never resolve silently. A conflict leaves the rebase stopped: on the user's yes to
undo it, send a new `@git-operator` dispatch, `<branch>` as its expected starting branch, whose
list is only `git -C <repo> rebase --abort`. Still not resolved → stop report.

## 3. Context delta, not a fresh sweep

**If `context.md` is older than your memory-refresh cadence**, refresh the destination layer
first, with a `@context-gatherer <TICKET-ID>` dispatch (tier `standard`), never a session read.
An out-of-date sweep is worse than none, because it reads as current. Tell it to scope the
sweep to the map's Destination, not to this ticket, and to also write a copy to
`<chart folder>/context.md`, headed by this stamp as the first line:

```markdown
> **Swept:** <date>, at chart time, scoped to the destination.
> Older than your memory-refresh cadence? Refresh the destination layer before trusting it.
```

Then invoke `@context-gatherer <TICKET-ID>` (tier `standard`) for **the delta only**: what this
ticket touches that `context.md` does not already cover. Pass it the ticket's Question and
`context.md`'s path, and tell it that file is the baseline. If its `## Stale memories` section
is not `none`, relay its warning line to the user verbatim and carry on; a stale memory does
not stop the flow. A gatherer that returns `HALTED` or `blocked` → stop report.

**One sweep is not enough for a multi-week map, and that is why this step exists.** The
destination-scoped sweep reaches the obvious neighbours. It does not reach the landmine one
hop out from a ticket that did not exist when it ran.

## 4. Plan — and stop if it meets a decision

Invoke `@planner <TICKET-ID>` (tier `heavy`). Its brief says:
- This is chart ticket `<KEY>#<NN>`, a `make:<layer>` one. Its scope is the ticket's Question
  and `map.md`'s Destination and Notes. The baseline under the gatherer's brief is
  `context.md`, at its path. Write `planner.md` anew.
- Per repo, one of: "`<branch>` exists and is checked out: cut no branch", or "not cut yet:
  cut `<branch>` only if a track lands in this repo". For a repo Notes does not name: where a
  track lands there, check out its `<TICKET-ID>_*` branch that is not merged, or cut
  `<branch>`, named as step 2 says, if it has none.
- A repo whose `<branch>` is on origin (`git -C <repo> branch -r --list origin/<branch>` prints
  it) is already pushed. With the user's yes at the tier gate, this ticket adds a new commit on
  it, or amends the unpushed one already there. No pushed commit is amended and the branch is
  never rebased.
- `## Final commit message` is the message `map.md`'s Notes give for that repo, **word for
  word**. Write none of your own, except for a pushed repo: where
  `git -C <repo> rev-list --count origin/<branch>..<branch>` prints `0`, write the new commit's
  message, in the commit convention's format, saying what this ticket does; else keep the
  unpushed commit's message. For a repo Notes gives none, say so there.
- `slice-count` is `1`, and the one layer is `<layer>`. A track that covers more than one area
  or more than one repo is split into parts in `## Track allocation`, listed in run order, each
  with its repo and its own tier.
- After a stopped run: the last `## <KEY>#<NN>` section of `reviews/<repo>.md`, at its path, so
  the plan covers what is left.

A planner that returns `HALTED` or `blocked` → stop report.

The planner will end with open design questions. Take each one and **dispatch one
`@serena-lookup` per question**, all in one message, after the `check-code` short check, each
at its starting tier. Note what the code settles under its question in `planner.md`, with the
`file:line` the lookup returned.

**Whatever survives that is a real decision, and it ends this command.** You do not write it
into the chart. You hand it back as step 8's **decision report**, do no more work on the
ticket, and say that the question now needs the human.

Filing the `grilling` ticket, adding it to this ticket's `Blocked by:` and posting the
progress comment all belong to `/resume-massive`. Answering the question here would spend
the context the implementation needed, and bury the answer in a make ticket where nobody
looks for it.

**Then, before the gate, check each repo the plan has a track in:**
`git -C <repo> branch -r --list origin/<branch>`. Where it prints the branch, the branch is
already pushed, and the gate says so.

**No decision left? Stop for the tier gate.** Show the user each track's tier and its
criterion, the reviewer tier and the `final review` proposal, and get approval inline — this
is a stop for a yes, not a session end. A `deep` or `critical` tier needs an explicit yes.
Where Notes has no commit message for a repo in the plan, ask for one here, write it into
`planner.md`, and repeat it in your hand-back, for the map's Notes.

**For each repo whose branch is already pushed, say it plainly and ask for a yes:** the branch
is already pushed, and amending it would need a force-push, so this ticket's work goes on as a
new commit on the same branch, an exception to one commit per branch; after APPROVE, the plain
push of step 7, under its last-make-ticket check, updates the open MR/PR, and no second one is
opened. Where the branch already holds an unpushed commit, say that this ticket amends it
instead. On yes, write `<repo>: approved extra commit: yes — <who/when>` under
`## Extra commit` in `ticket-analyzer.md`; where step 1 found that line, say so and do not ask
again. On no → stop report. The next step is theirs: merge that MR/PR, delete the branch
locally and on origin, then run this ticket again, which starts a new branch from the updated
main branch. Where the user says that MR/PR is already merged, the branch is merged: run
step 2 for the repo as *not cut*, send @planner back to cut the fresh branch (`pass: re-plan N`;
ask first), and tell the user to delete the old local one, or each later run will ask which of
the two it is.

At the gate the user may:
- **Approve.** Record the answer in `planner.md` as `approved tier:` lines, one per track or
  part, and one `approved final review: run | skip` line.
- **Name another tier.** Theirs stands: record it the same way.
- **Change the design.** Send @planner back to revise (`pass: re-plan N`; it is `heavy`, so ask
  first), and show only what changed.
- **Say no.** Stop report.

## 5. Implement — one specialist, named by the label

**Capture the review base first.** For each repo a track lands in, check that `<branch>` is the
current branch (if not, stop report), read `git -C <repo> rev-parse HEAD`, and write
`<repo>: <sha>` under `## Review base` in `ticket-analyzer.md`. Where step 1 found a review
base for the repo, write that sha, not the current one. Commits are amended from here on, so
this sha is what still shows this ticket's own delta.

`make:<layer>` dispatches `@<layer>-specialist`, and that specialist's own file says whether
its layer ships tests — on the fallback, its `tdd` line does. Dispatch once per track or part
in `planner.md`'s `## Track allocation`, one at a time, in its order. Where that repo has no
`.claude/agents/<layer>-specialist.md`, the dispatch follows the `## No specialist — the
fallback dispatch` section of the `dispatch-weight` skill.

Each prompt names the chart ticket `<KEY>#<NN>`, the repo path, `<branch>` as the expected
branch, `planner.md` as the plan, and that repo's commit rule (below). Other tickets'
handoffs sit in the same folder: the only upstream ones are this ticket's earlier parts, which
the prompt names. With more than one part, give each its own handoff file,
`<layer>-specialist-part<n>.md`, so none overwrites another.

**Dispatch each on its approved tier**, by /start-ticket's dispatch rule: set model and effort
from the tier's one ladder row on every dispatch call, as the `dispatch-weight` skill defines
it, and never `low`. The planner in step 4 classified it over what this ticket actually
changes, and the user approved it at the tier gate; a pin is a minimum. **The label chose the
layer, not the tier** — a `make` can be one file or a contract with callers in three repos,
and the label says nothing about which. A red or incomplete pass is never re-run silently:
classify again, ask the user, and step that agent up one tier only with their consent
(`pass: fix N`). On a no → stop report.

**The label already chose. There is no track allocation across layers**, no slice fork,
no aligner, no integrator. Charting decomposed this map already; slicing a chart child again
is slicing twice.

**One commit per repo, amend-as-you-go.** The first ticket to commit on a branch uses the
message from `map.md` Notes. Every later one amends into it. Never rewrite the message. If
it no longer describes the work, stop and surface it. Never stage AI-infra files. Explicit
paths in `git add`, never `-A`, never `.`.

**One exception: a branch that is already pushed,** with the yes from the tier gate. Where
`git -C <repo> rev-list --count origin/<branch>..HEAD` prints `0`, the work is a new commit with
the message in `planner.md`; else it amends that unpushed commit, review-fix passes included. A
pushed commit is never amended, a pushed branch is never rebased, and nothing is force-pushed.

## 6. Review — every make ticket

Review always runs, on this ticket's delta. Dispatch `@repo-reviewer <TICKET-ID>` once per
repo this ticket changed, all in one message, at the approved reviewer tier. First re-check
that tier against `git -C <repo> diff --stat <base> HEAD`, `<base>` being the repo's review
base, and ask if the diff raises it. Then, **only if `approved final review: run`**, dispatch
`@release-reviewer` in ticket mode as the judge, as `/start-ticket` step 6 does — no agent
dispatches another. Its tier follows the *Reviewer tier* rule of the `dispatch-weight` skill:
the highest per-repo reviewer tier, and at least `heavy` when more than one repo changed. On
`skip`, put `final: yes` in each reviewer's prompt, and **you** write `repo-reviewer.md`: one
repo → a copy of its `repo-reviewers/<repo>.md`; several → their concatenation, with the worst
verdict as the verdict.

**Every reviewer's prompt, the judge's included, says:**
- This is chart ticket `<KEY>#<NN>`, a `make` ticket from a map. The ticket to re-fetch is that
  chart ticket, at its path or tracker reference, not `<TICKET-ID>`.
- The MR/PR description takes no closing line, only `Ref: <TICKET-ID>`. Leave `Closes` out.
- The review base of each repo. This ticket's delta is `git -C <repo> diff <base> HEAD`, and a
  first pass judges that, not the whole branch. The MR/PR description still covers the whole
  branch: `reviews/<repo>.md`, at its path, says what earlier tickets did.
- For a repo with an approved extra commit: the branch was already pushed, and by the user's
  yes the work since is one new commit on the pushed ones
  (`git -C <repo> rev-list --count origin/<branch>..HEAD` prints `1`). That is right there.
- This ticket's handoff files, by name: `ticket-analyzer.md`, `context-gatherer.md`,
  `planner.md`, each specialist handoff, and the review files this run has already written
  (`repo-reviewers/<repo>.md` of each changed repo, `repo-reviewer.md`). Any other file in the
  folder belongs to another ticket: do not read it. An older review file there is written over.

**The verdict decides:**
- `APPROVE` → append it (below), then step 7.
- `REQUEST CHANGES` → `/start-ticket`'s re-pass rules: **no automatic re-dispatch.** Show the
  proposed tiers and causes and ask, per specialist; the ask covers the fix and its re-review.
  On a yes, the specialist fixes the findings and amends (`pass: review-fix N`), and the
  re-review is mandatory (`pass: review-fix N`, same review base). Every further
  `REQUEST CHANGES` asks again. On a no → append, then stop report.
- `BLOCKED` → append, then stop report. Do not re-dispatch.

**Append the final `repo-reviewer.md` to the chart's `reviews/<repo>.md`**, for each changed
repo, **as a new `## <KEY>#<NN>` section, in this same session**, whatever the verdict.
Create the file if it is missing. Latest last: a ticket's last section is the one that counts.
Put `Review base: <sha>` under the heading, the repo's `approved extra commit:` line under
that where it has one, then the review, the MR/PR description included, its own headings pushed
down to `###` and lower. Handoffs are never a durable store.

## 7. Push — after APPROVE, and after the repo's last make ticket

A push before the last amend would need a force-push later, and that is hook-blocked. So for
each repo this ticket changed, ask the adapter for *the whole graph* now, from the tracker, not
from memory or the map's text. List every **other** `make:` ticket that is not resolved or
closed, blocked and claimed ones included. Count each one for this repo unless its own text or
layer shows that it belongs to another repo.

- **Any left** → do not push. Say that `<branch>` in `<repo>` stays local, and name the tickets
  still to build.
- **None left** → dispatch `@git-operator` (tier `light`, the repo path, `<branch>` as its
  expected starting branch, the handoff folder `handoffs/<TICKET-ID>/`) with
  `git -C <repo> push -u origin <branch>`. On a branch that is already pushed, this plain push
  updates the open MR/PR: open no second one.

**`@git-operator` pushes the branch where `~/.claude/repo-allowlist` permits it**, and the push
hook decides. A `blocked` return, or a repo with no `origin`, leaves the branch local: say so
and why. **Never merge**, and never push the trunk. A branch left local is pushed by a later
make ticket for that repo; if none gets built, the push is the user's.

## 8. Hand back — do not close the ticket

Every exit is text for the caller: one fixed first line, its content, then the `next-steps`
block. This command never comments on a ticket and never closes one.

**Approved** — `BUILD RESULT: approved — <KEY>#<NN>`, then the **draft resolution comment**,
for `/resume-massive` to post:

```markdown
<one-line gist — what this ticket settled or delivered. This line is contract.>

Files: <paths>
Commit: <per repo: sha, branch, and `pushed` or `local — <why>`>
Design decisions worth keeping: <the ones the code alone will not tell the next session>
Review: APPROVE, in reviews/<repo>.md under ## <KEY>#<NN>
Tier: <the tier each specialist ran at, from its Dispatched: line>
```

A `make` ticket closes when it is built, and `/resume-massive` does that: it posts this comment
with an explicit `close` item for the ticket, in one batch the user approves. No MR/PR closes a
chart ticket, so no closing line goes anywhere.

**The design decisions belong in that comment**, not in a handoff file. Handoffs are gone by
morning. The ticket is the durable record of what this child decided.

**Decision** — `BUILD RESULT: decision — <KEY>#<NN>`, then the **decision report**: the question,
phrased so a human can answer it, how far the implementation got, and any branch cut on the way.

**Stopped** — `BUILD RESULT: stopped — <KEY>#<NN>`, then the **stop report**, for every other
end: the reason; what is on disk (branches, commits, uncommitted changes, the review section);
and that the ticket is still open, its claim as it was. No resolution comment is drafted, no
line says the work landed, and nothing closes.

If a human ran this command directly, say plainly that the ticket is still open and still
claimed, and that `/resume-massive <KEY>#<NN>` is what records this result on the map.

**Then the `next-steps` block**, at every exit. After *approved*, it carries the branch, the sha
and the files, lifted from the comment rather than re-derived; on a branch that was already
pushed, it says whether the push updated the open MR/PR or the new commit is still local. After
*decision* or *stopped*, it says what the user does first. Its next command is `/resume-massive <KEY>#<NN>`, in a **fresh**
session, because one ticket per session is what the map is sized for. After a failed guard, the
next command is the move the guard's line names.
