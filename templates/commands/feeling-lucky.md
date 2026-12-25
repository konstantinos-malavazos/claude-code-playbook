---
description: Walk a stage 2 charting map unattended - claim, resolve, close, graduate the fog, repeat. Grillings are answered by @decision-steward on the record, never silently. Stops at a guess it cannot take back, at anything that is the owner's to say, and always at the tail. Solo path only, and never on a shared tracker. Keeps its guess ledger under .claude/.
argument-hint: <effort-slug> [--max <n>] — which map to walk; --max caps iterations (default 12)
disable-model-invocation: true
---

# Feeling Lucky — $ARGUMENTS

Walk the map named by `$ARGUMENTS` until it ends or something stops you. Nobody is
watching.

**After step 0, read [`docs/solo/08-feeling-lucky.md`](../../docs/solo/08-feeling-lucky.md)
first. It owns the method.** Then the `charting` skill and your tracker adapter: charting owns how a ticket
is resolved, the adapter owns what each verb means on your tracker. This file is the
**driver** — the guards, the loop, the ledger and the halt table.

Three hard rules, nothing overrides them:

- **One ticket per iteration, one fresh context per iteration.** A ticket is *sized* to a
  fresh context. Never resolve two in one.
- **Never touch the massive-ticket flow.** `/start-massive`, `/resume-massive` and
  `/build-chart-ticket` are a different **path**: team-only, over a codebase somebody else's
  ticket described. This command does not drive them, is not driven by them, and grants
  nothing on that path.
- **Never modify `/start-ticket`, `/resume-ticket`, `/fix-ticket`, `/test-ticket`** or any
  agent they use.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the launch guards and the max-tier ask, the `map.md` and frontier reads, the memory reads, the evidence pack, the citation check (unless it points into code), the poster-batch drafts, the `git status --short` read and the commit-message file, the ledger, guesses and summary files, the picture file, the checkpoint line.
Dispatched in this flow: code questions → @serena-lookup, grillings → @decision-steward, research → the research agents the `research` skill describes, tracker writes → @poster, git changes → @git-operator. Anything not listed inline is a dispatch.
The launch max tier approves every dispatch up to it, @poster and @git-operator included.

## 0. Guards — once, before iteration 1

Stop with a plain sentence if any fails. Do **not** fix them on the way past.

| Check | Fail how |
|---|---|
| the adapter answers **no** to *"is this a shared place?"* | this tracker is shared. A night of unattended comments and closes is the largest batch of tracker writes this playbook produces, and guardrail 2 — *ask before writing where others can see it* — holds solo. Walk it by hand |
| **on GitHub:** you can make the whole-graph GraphQL call | the REST frontier filters on `issue_dependencies_summary.blocked_by`, which **lags a close**. See [step 2.2](#2-the-loop). Without the graph call this walk cannot compute a frontier it can trust |
| the map exists | no such map. `/charting` starts one |
| **at least 3 tickets are already closed** | this map has decided `<n>` things. `grounded` means *the record settles it*, and an empty record settles nothing. Chart the first few yourself |
| **no ticket is claimed to a name other than yours** | `<NN>` is claimed to `<who>`. Somebody else is on this map, and this mode has no standing to answer their decisions |
| the frontier is not empty right now | nothing takeable. Resolve the map by hand to find out which ending you are in |
| this repo is **allowlisted for push**, and `block-secret-staging.sh` is **installed** | this walk pushes to `main` unattended. Not listed means no. And the secret hook is the only thing that reads a diff tonight. Without it, one `.env` written at 3am is in the history for good |
| `git config user.email` is the identity you meant for this repo | every commit tonight carries it, and you are not there to notice the wrong one |

**No argument is not a prompt to go looking.** Refuse and ask which map.

**Then ask one launch question: the max tier for the walk.** Offer `heavy` as the default,
so `@decision-steward` (starting tier `heavy`) can run. Tiers and their model and effort are
the ladder in the `dispatch-weight` skill. **The answer is the approval for every tier up to
it** — `deep` and `critical` included, if picked here — because nobody is there to ask once
the walk starts. Record it at the top of this walk's section in `ledger.md`, so
`/feeling-very-lucky`'s handoff carries it. Any dispatch that needs more than the max halts
the walk (`tier`).

## 1. Set the counters

```
iterations       = 0
max              = --max if given, else 12
consecutive_soft = 0        # guessed or yours in a row — resets on any grounded answer
```

Create `.claude/lucky/` with `ledger.md`, `guesses.md` and `summary.md` if absent. **Append;
never rewrite.** A previous walk starts a new dated section. The record of what happened
unattended is the one thing here that cannot be recomputed.

**`.claude/lucky/`, never the tracker and never beside the tickets.** A ticket is a project
record; a log of what an agent did overnight is AI infra, and stays out of the commit.

## 2. The loop

Each iteration is a **fresh context**. Repeat until step 5 halts you.

1. **Open `map.md` low-res** — Destination, Notes, Decisions so far, Not yet specified, Out
   of scope. **Not** every ticket body; that is what the map exists to spare you.
2. **Recompute the frontier, by asking, never from a summary.** Open, unclaimed, and every
   blocker checked in **its own record**: a stored `Blocked by:` line is a claim about the
   past, and so is a cached count. Never carry the frontier between iterations.

   > **On GitHub this means the GraphQL whole-graph call, not the REST frontier query.**
   > `issue_dependencies_summary.blocked_by` lags a close by ~30 s (verified), so it
   > *"silently hides a ticket that just became takeable"*. One iteration closes a blocker.
   > The next reads the count, sees nothing takeable, and calls a live map finished. GraphQL
   > `blockedBy` was correct at the same instant the count was wrong. On local-markdown and
   > Jira the stated frontier already reads each blocker's real state. Nothing to change.
3. **Frontier empty → halt**, reason `ending`. **Only the tail left → halt**, reason `tail`.
4. **Take the first takeable ticket. Claim it before any work, then read the claim back.**
   The claim is a one-item poster batch (`poster-batch-<n>-claim.md`, [posted as
   below](#posting-a-batch)). **The poster reads it back; a mismatch stops the walk.** A
   claim that silently failed to write looks exactly like one that worked. Here it costs the
   whole night, because the next iteration takes the same ticket.
5. **Resolve it** — [step 3](#3-dispatch).
6. **Draft the record batch** (`poster-batch-<n>-record.md`) — steps 6–8 are its items, and
   `@poster` posts it once step 8 is drafted. The order is: the comment, the close, the claim
   clear, step 8's new tickets and closes, then step 7's rewrite last, so every `#{<name>}`
   follows its creator. First the **resolution comment, gist first**: write what was decided
   **and why**, plus the basis. The *why* is what the next session cannot reconstruct, and
   nobody watched this one. Then an explicit **`close #<id>`** item naming this ticket by its
   literal number, then the claim clear.
7. **Regenerate `Decisions so far` whole**, as the last item of the same batch: every closed
   ticket's first line, in number order. Never append. **Re-read `map.md` immediately before
   drafting it**, never from the copy loaded at iteration start.
8. **Graduate the fog** — ticket what the answer just made visible, as `create ticket` items
   in the same batch. Each carries `key: <name>`, comes before any item that needs its id (a
   `Blocked by:` line, the map's lists), and that item writes `#{<name>}` where the id goes.
   **Remove the graduated patch from *Not yet specified*** in the `Decisions so far` rewrite,
   so it lives in one place. A resolution that hands an action to a person outside the
   session — an install, a sign-in, a device to get — becomes a `task` under the map, a
   `create ticket` item claimed to them; like every `task` here, it does not halt the walk.
   Anything the decision put past the destination gets its own explicit **`close #<id>`** item,
   with one line why, and that line goes under *Out of scope* in the same rewrite. **Then,
   once the poster has reported, regenerate the picture** if the page template is installed,
   per the `charting` skill — write the file, do not open it. Whoever looks in the morning
   sees the map as the walk left it.
9. **Commit and push to `main`, if this iteration changed the repo.** Write the message to
   `.claude/lucky/commit-msg.txt`, in your `commit-conventions` format, naming the ticket.
   Read `git status --short` for the explicit paths: never `-A`, never `.`, and never
   `.claude/`. Then **dispatch `@git-operator`** with the repo path, the expected starting
   branch (`main`), the handoff folder for `git-operator.md` (`<workspace>/.claude/handoffs/<effort-slug>/`),
   the message file's path and this exact ordered list: `add <the explicit paths>`,
   `commit -F .claude/lucky/commit-msg.txt`, `push`. One commit per iteration. **The list
   carries no amend, no rebase and no force, and nothing else.** A `blocked` or `failed`
   return stops the walk, and the ledger gets the output verbatim.

   > **Append, never rewrite.** The rest of the playbook amends as it goes; that stops at
   > the push. Once a commit is on the remote this walk only adds to it — no amend, no
   > rebase, no force. Nothing else tonight is going to notice a history that got rewritten
   > underneath it.
   >
   > **Nothing to commit is the normal case on a hosted-tracker map.** The decisions live
   > on the tracker, not in the working tree. Skip the step and say so in the ledger.
10. **Append one line to `ledger.md`**, with the tier each dispatch this iteration ran at,
    bump `iterations`, then run the `context-checkpoint` skill with `--gate
    after-iteration-<n>` and test [the halt table](#5-halt).

### Posting a batch

Every tracker write in this walk is an item in a poster batch, and `@poster` is the only
thing that posts one. Draft each batch into
`<workspace>/.claude/handoffs/<effort-slug>/poster-batch-<n>-<claim|record>.md`, where `<n>`
is the iteration, and dispatch `@poster` at `light`, with the `Dispatched:` line and the
batch file's path and its folder. The method is the `charting` skill's, under *Every write
goes through the poster*: the `key:` and `#{<name>}` placeholders, close only by an explicit
item, never delete, and the failure rules. Three things hold here on top of it:

- **No approval line is asked for or written.** The guard lets this walk run only on a
  tracker that is not shared, and the launch max tier approves the poster dispatches. The
  walk never adds `approved: yes` to a batch.
- **A close is an explicit `close #<id>` item, and nothing else closes.** The walk drafts one
  for the ticket it just resolved (step 6) and for what it put out of scope (step 8), each
  naming a literal id. No comment, state edit or body rewrite closes a ticket. The walk
  never deletes one: it closes it with a comment that says why.
- **A `blocked` return stops the walk.** Nobody is there to post by hand, so the text the
  poster returned goes into `summary.md`.

## 3. Dispatch

| `Type:` | What happens |
|---|---|
| `grilling` | [the two-agent conversation](#4-answering-a-grilling) |
| `research` | one background subagent at tier `standard` — model and effort from that row of the `dispatch-weight` ladder, with the `Dispatched:` line, inside the launch max tier, never re-dispatched — with the `research` skill's discipline in its prompt and **its role stated in one line** — a cold searcher on this one question. That pair is the persona; no template is written for it. Findings to `research/`. **Claim it to the agent** in a one-item poster batch, posted before you dispatch it. The iteration that dispatched it owns it: wait in that iteration, **checking on it at each multiple of its stated expectation**. It runs in its own context, so its reading does not fill this one. Keep the turn while it runs: go on to the resolution comment and the close ([step 2.6](#2-the-loop)) only once it has reported or has been reported as overrun, and the comment records its findings or the overrun. A session that stops early can take its background agents with it |
| `task` | **claim it to the owner and comment what is being asked and when**, as one poster batch, then move on. It does **not** halt — claiming is what takes it off the frontier so the walk continues past it |
| `prototype` | **halt**, reason `prototype`. Reacting to something rough *is* the ticket |
| `make:<layer>` | **halt**, reason `no-chain`, kept on purpose. No stack has been chosen yet: stage 2 has no declared chain because the stack is decided on this map's tail. A `make:<layer>` here is charting reaching past its stop, and an unattended walk does not build, so the no-specialist fallback does not apply here |

## 4. Answering a grilling

**You are the interrogator. `@decision-steward` is not you.**

1. **Try the code and memory first.** Settle what you can from memory (inline) and from
   code through `@serena-lookup`: run the `check-code` short check, then dispatch it with
   the `Dispatched:` line, one question per dispatch, inside the launch max tier. Record
   each answer with its `file:line`. Anything answered this way is a lookup, not a decision,
   and never reaches the steward.
2. **Build the evidence pack.** The shape is in
   [`decision-steward.md`](../agents/decision-steward.md): the map's Destination, Decisions
   so far, Not yet specified, Out of scope and Notes; the ticket's Question and Comments; and
   whatever memories exist. **That pack is the whole of what it sees**: no repo, no
   transcript, and nothing it can fetch with.
3. **Invoke `@decision-steward`**, once, with the pack, at tier `heavy` — model and effort
   from that row of the `dispatch-weight` ladder, with the `Dispatched:` line. Above the
   launch max tier → halt, `tier`.
4. **Check the citation resolves.** On a `grounded` answer, open the thing it cited and
   confirm it says what it was quoted as saying. Opening the cited ticket, doc or memory is
   a gate read. A citation into code goes to `@serena-lookup`. **An invented or unquotable
   citation is a `guessed` answer.** Downgrade it yourself and log that you did. Skipping this check makes
   `grounded` a label the steward awards itself, and the whole structure collapses to one
   agent guessing confidently.
5. **A vague answer halts the walk**, reason `fog`. The `grilling` skill's rule — never
   accept an answer too vague to implement — still applies with a steward on the other side,
   and asking the steward again would be a repeat, which needs a person to approve it. Log
   what was missing.
6. **Append to `guesses.md`** for any `guessed` or `yours` answer: the question, the answer
   taken, the reversibility, and what would settle it.
7. Counters: `grounded` → `consecutive_soft = 0`. Otherwise → `+1`.

## 5. Halt

Test after every iteration. First match wins; there is no "carry on and see".

| Condition | Reason to log |
|---|---|
| basis `yours` | `yours` |
| basis `guessed` **and** reversibility is `A RE-CHART` | `irreversible-guess` |
| only the tail is takeable | `tail` |
| `consecutive_soft >= 3`, or the steward's answer is too vague to implement | `fog` |
| `iterations >= max` | `cap` |
| frontier empty | `ending` |
| a `prototype` ticket | `prototype` |
| a `make:<layer>` ticket | `no-chain` |
| a ticket appeared claimed to another person | `handoff` |
| a dispatch needs a tier above the launch max | `tier` |
| `context-checkpoint` says `recommend-handoff` | `context` |

**`tail` is the one that will fire most, and it is not a failure.** *Name the stack* is the
most expensive decision on this path — the bootstrap, the layer chain and all eight seam
checks hang off it, and undoing it is not a ticket, it is starting again.

**`fog` and `cap` are not failures either.** Three soft answers in a row means the map was
charted in more fog than anyone realised. The cap is the budget doing its job — [a hook
cannot see token spend, but a loop can count its own
iterations](../../docs/solo/08-feeling-lucky.md).

**`tier` is the budget's other half.** The launch max is the only approval an unattended walk
has, so a dispatch above it waits for a person instead of approving itself.

**`context` is not a failure.** It is the session budget, as `cap` is the iteration budget.

**Never call the map abandoned.** Only the owner can, and they are asleep.

## 6. The handoff

Write `.claude/lucky/summary.md`, and print it:

```
Walked <n> of <max>. Halted: <reason>.

Guessed: <n> — see .claude/lucky/guesses.md      ← read this first
Yours:   <n> — <the questions, one line each>

Resolved: <ticket numbers and gists, one line each>
Waiting on: <ticket — the thing, and who owns it>
Progress: <n> of <m> resolved.
Tier spend: <max tier> max — <dispatches per tier, e.g. heavy ×4, standard ×2>
Next: <the command, or the ticket that needs you>
```

**Lead with the halt reason and the guesses, never with the count of tickets closed.** Nine
tickets closed on three guesses is not a good night, and a summary ordered by volume hides
that.

**Then the `next-steps` block**, under the summary. `.claude/lucky/guesses.md` is read
**before** anything else, so it is the first thing the block hands the user. Say the commit
state of every branch the walk touched — it ran unattended, and nobody watched those commits
being made — and that the next command runs in a **fresh** session, because the walk spent
this one.

## Never

- **The shared-tracker guard is checked once and never re-interpreted later.** It does not
  soften as the night goes on.
- Never record an answer without its basis.
- Never report a stalled map as finished.
- Never close a ticket except by an explicit `close #<id>` item in a poster batch, and never
  delete one.
