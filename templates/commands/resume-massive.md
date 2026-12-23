---
description: Walk a chart - pick the next takeable ticket, claim it (research is never claimed), dispatch it by type, then do the bookkeeping: gist, close, regenerate the decision list, graduate the fog. Owns the three endings - done, stalled, abandoned. On done it runs the closing review sequence and banks the map's memories. One ticket per session, research excepted.
argument-hint: <TICKET-ID>[#<NN>] — optional; omit to pick up the only map in flight, add #<NN> to name the ticket
disable-model-invocation: true
---

# Resume Massive — $ARGUMENTS

Walk the map in the chart folder, one ticket, then stop.

**After step 0, load the `charting` skill and read your tracker adapter.** Charting owns the method,
the adapter owns what each verb means on disk. This file is the workspace binding, plus the
bookkeeping, which is yours alone.

Three hard rules, nothing overrides them:

- **Zero tracker writes.** The development ticket the effort hangs off is read-only. The
  session ends with text for the user to paste. **Map writes are this session's to draft and
  approve, and only `@poster` posts them, from this session's batch — or the user by hand,
  where it returns `blocked`.** Creating, claiming,
  commenting on and closing *this chart's* tickets is most of step 5. No command you run and no
  other agent writes the map: none of them knows whether the run was asked for. The two words
  are not interchangeable. Where the adapter puts the chart on a shared tracker, a map write is
  still seen by everyone. The one map write this session makes itself is the closing `State:`
  stamp on a local `map.md` (step 8).
- **One ticket per session** — `research` is the only exception, because it runs in a
  background context and does not spend this one.
- **Never modify `/start-ticket`, `/resume-ticket`, `/fix-ticket`, `/test-ticket`** or any
  agent they use.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the chart listing, the `map.md` read, the frontier and whole-graph fetches, the claim and blocker reads, the label check, a ticket's comments before a draft, the memory query before the closing drafts, the read-back of a hand-posted batch, a findings file already in `research/`, the ticket's sections in the chart's `reviews/`, the closing verdicts in `reviews/`, the read-only git reads (branch, sha, `log`, `diff --stat`, `config user.name`), the grilling interview, the closing-tier ask, the round-2 choice and the one after a refused findings batch, the resolution comment, poster-batch and memory-batch drafts and gates, the settled-names gate, the `State:` stamp, the picture file, the paste-in text, the checkpoint line.
Dispatched in this flow: make tickets → `/build-chart-ticket`, research → the research agents the `research` skill describes, a `prototype` ticket's build → general-purpose, closing reviews → @release-reviewer and @map-reviewer, tracker writes → @poster, memory writes → @memory-writer, the session's own git changes → @git-operator (pipeline agents keep the git their charters give them), the settled names' copy → general-purpose (a light writer), the review of that copy → general-purpose (read-only). Anything not listed inline is a dispatch.

## Every dispatch
Set model and effort from its tier's one ladder row, and put the `Dispatched:` line, as the
`dispatch-weight` skill defines it, in its prompt, to be copied as its handoff's first line.
The `pass:` values of this flow (`/build-chart-ticket` names its own):
- `re-sweep 1` — the second `@map-reviewer` run of the closing sequence.
- `resume N` — an agent sent again for new input: a re-drafted batch, re-approved memory
  entries, or a run that ended with no result.
- `continue N` — the rest of a part whose agent ran out of room.
- `initial` — every other dispatch, a new batch included.

## 1. Find the map

- `$ARGUMENTS` given → the part before any `#` is the map's key, `<KEY>`; that chart folder.
  Missing → say so and stop. `/start-massive` charts one. A `#<NN>` after it names the
  ticket for step 3 — `#7` and `#07` are the same ticket.
- Not given → list the charts, **skipping every map whose `map.md` opens with
  `State: closed`**. Exactly one left → take it. Several → **ask which**, showing each with
  its destination and its open count. None left → say every map is closed and stop.

A closed map's folder stays on disk as the record. A map with no `State:` line at all is open.
The stamp is written once, at close.

## 2. Load it low-res

`map.md` — Destination, Notes, Decisions so far, Not yet specified, Out of scope. Nothing
else: the frontier in step 3 is computed live, from disk, every session.

Do **not** read every ticket body. That is what the map exists to spare you.

## 3. Choose, then claim

`Claim:` names whoever holds a ticket. **The operator** is the user running this flow: their
tracker login, or on a local chart their `git config user.name`. A claim in that name was left
on by an earlier session, and the ticket is **resumable**. A claim naming anyone else is not
yours.

**Takeable** means open, every blocker `resolved` **on disk**, and unclaimed or claimed to the
operator. Read each blocker's file. A `Blocked by:` line still says blocked long after the
blocker closed.

- The user named a ticket — in `$ARGUMENTS` or in words → take that one. Where it is not
  takeable, say why and stop rather than picking another.
- Otherwise, in this order: a takeable ticket the operator already holds, other than a `task`;
  then the first on **the frontier** (open, unclaimed, unblocked); then a `task` the operator
  holds.

**Nothing takeable → go to step 7.** Something is ending. Work out which thing. The user may
also call the map abandoned at any point: that is step 7 too.

**A `research` ticket is never claimed**, on any tracker: a hosted tracker takes only real
users as assignees. A second session could start the same one; that is accepted, so add no
other lock.

Claim any other ticket before any work: a one-item poster batch (`poster-batch-3.md`, posted as
under *Posting a batch* below) that sets `Claim:` to the operator's name and the date. **Go on
only when `@poster` returns `done`.** It reads the claim back, and a claim that silently failed
to write looks exactly like one that worked. On anything else, say what it returned and stop; a
`blocked` goes through the hand-post under *Posting a batch* first. A ticket the operator
already holds needs no new claim.

**A claim naming anyone else is a handoff, not a stale claim. Never take it over.** Say who,
and how long it has sat, and stop. One case is not a take-over: a `task` the user reports its
holder has done → record it (step 5).

## 4. Dispatch by type

| `Type:` | What happens |
|---|---|
| `make:<layer>` | First look for this ticket's `## <KEY>#<NN>` sections in the chart's `reviews/<repo>.md` files. **Where there is one, and in every file that has one the last ends in `APPROVE`, the ticket is built: record it, do not rebuild it** (step 5, *Already reviewed*). Otherwise `/build-chart-ticket <KEY>#<NN>`. It guards, stops for its own tier approval, implements with the one specialist the label names, or the fallback where that repo has none, and hands back one `BUILD RESULT:` exit, which step 5 records. It does not close. The close is yours, by an explicit item in step 5's batch |
| `grilling` | **you** run it, here, with the `grilling` skill. The human decides. An agent that answers its own grilling question has broken the ticket, not finished it |
| `research` | **Where `research/<NN>-<slug>.md` is already in the chart folder, send no agent: record the ticket from that file** (step 5). A user who turns that batch down can have the research sent again (`pass: resume N`). Otherwise one background agent at tier `standard` (model and effort from that row of the `dispatch-weight` ladder, with the `Dispatched:` line), with the `research` skill's discipline in its prompt and **its role stated in one line** — a cold searcher on this one question. That pair is the persona; no template is written for it. Findings to `research/<NN>-<slug>.md` in the chart folder. **The agent posts nothing to the tracker:** its prompt says so, and asks for a one-line gist and that path back. No claim batch goes before it. Carry on while it runs — state how long you expect it to take, and **check on it at each multiple of its stated expectation**. Keep the turn while it runs: end the session, by any step, only once it has reported or has been reported as overrun. An overrun is never re-dispatched without asking. A session that stops early can take its background agents with it. **When it has reported, record it by step 5:** one approved batch with the gist comment (the gist, then the findings path) and `close #<id>` |
| `prototype` | one `general-purpose` agent at tier `standard` builds a rough throwaway version, with the `prototype` skill's discipline in its prompt and its role stated in one line: a builder of something to react to, not to keep. It commits nothing. **The user reacts to it here** and decides, and that reaction is its review. Record the decision by step 5, as for `grilling` |
| `task` | the human does it — an account, an access grant, a file moved. A `task` the operator already holds: ask whether it is done. Done inside this session? Record what they report and what it now unblocks, by step 5. **Still outstanding when the session ends? Claim it to them** and comment what was asked and when — one poster batch (`poster-batch-4-handoff.md`), drafted and posted before the session ends |

**Claiming a handed-off ticket is not bookkeeping politeness. It is what lets the map
finish.** An unclaimed handoff is open with no `Blocked by:` edge, so it never leaves the
frontier, so step 7 never runs.

## 5. Record it — this is the part only you do

A `/build-chart-ticket` hand-back is recorded by its first line:

| First line | Record |
|---|---|
| `BUILD RESULT: approved — <KEY>#<NN>` | *A resolved ticket*: one approved batch posts the resolution comment, `close #<id>` and the claim clear |
| `BUILD RESULT: decision — <KEY>#<NN>` | *A decision report* |
| `BUILD RESULT: stopped — <KEY>#<NN>` | *A stopped build*: no resolution comment, no close, the claim stays, a progress comment |

**Where the hand-back repeats a commit message, record it in the map's Notes**, on any of the
three: inside the map rewrite item that exit's batch already has, else as one more item,
drafted after re-reading `map.md`.

### A resolved ticket

Every other ticket type comes here too. One poster batch (`poster-batch-5.md`), items 1-4 in
this order:

1. **Post the resolution comment.** Leading gist on line one. The rest may run as long as it
   needs. For a make, `/build-chart-ticket` drafted it. For a grilling or a prototype, write
   what was decided **and why**. The why is what the next session cannot reconstruct. For
   research, the gist and the findings path. For a task, what was reported.
2. **Close** the ticket, and clear its claim: a `close #<id>` item naming the ticket by its
   literal id, and an item clearing the claim (`research` has none). No pull request closes a
   chart ticket: every close is an explicit item in a batch the user approves.
3. **Clear the operator's claim on each ticket this close unblocks**, one item each, where no
   other blocker of it is still open. Never clear anyone else's claim.
4. **Regenerate `Decisions so far`.** Ask for *the whole graph*, take every **closed**
   ticket's first line plus this ticket's own gist, in number order, and rewrite the section
   whole. Never append. **Re-read `map.md` immediately before drafting the rewrite**, never
   from the copy you loaded at session start.

**A ticket closed as out of scope is not a decision.** It gets its line under *Out of scope*
and stays out of *Decisions so far*, which records the route actually walked.

**Already reviewed** (step 4's `make` row) has no hand-back. Say that the review already
passed, and draft the resolution comment yourself, in the shape `/build-chart-ticket` step 8
gives, from the review section, the ticket and read-only git. Its `Commit:` line is the
branch tip, `pushed` where `git -C <repo> branch -r --contains <sha>` prints a branch, else
`local — not pushed`. A user who wants the ticket built again says so, and it goes to
`/build-chart-ticket` instead.

### A decision report

`/build-chart-ticket` hit a real decision and stopped. Filing it is yours, items 1-3 as one
poster batch (`poster-batch-4.md`):

1. Create a `grilling` ticket on the map with its question, at the next free number, with
   `key: grilling`.
2. Add `#{grilling}` to the make ticket's `Blocked by:` (`mark blocked`) — a later item in the
   same batch, so the poster fills in the id the first item got.
3. Post the progress comment, and **leave the claim on** (the batch carries no claim item).

Then **regenerate the picture** as step 6's last bullet says, and **end the session.** Do not
close anything, and do not start the grilling ticket — that is next session's one ticket.

**Every write in that list is a map write, which is why it sits here and not there.** A
command dispatched mid-session cannot be trusted with the map: it does not know whether the
run was asked for, so the session drafts every write and `@poster` posts it.

### A stopped build

Draft no resolution comment and no `close`. Post the progress comment, with the stop reason
and what is on disk, and keep the claim, as under *When the session ends mid-ticket*. Then
hand back.

## 6. Update the edges — after a resolved ticket

Resolving a ticket clears fog ahead of it. The bullets below make one poster batch
(`poster-batch-6.md`). Their map-body changes — fog patches deleted, *Out of scope* lines, a
commit message for Notes — are **one** rewrite item, drafted after re-reading `map.md` again,
because step 5 has just rewritten it.

- **Graduate** whatever is now sharp enough to state precisely into new tickets (a `create
  ticket` item each, with a `key:`), and **delete the graduated patch from `Not yet
  specified`**, so it lives in one place.
- **Rule out** anything the decision put past the destination: a `close #<id>` item for it,
  and one line under *Out of scope*.
- **Close or rewrite** tickets the decision invalidated: a close needs its `close #<id>` item
  and a comment saying why, and the poster never deletes. The number is burned, never reused.
- **A repo whose first make ticket only just graduated has no commit message in Notes.** Ask
  the user for one now, in your `commit-conventions` format.
- **Then regenerate the picture**, if the page template is installed at
  `~/.claude/dependency-graph.html` — last, after any handoff claim from step 4, so a
  handed-off ticket draws as claimed. Fill it per the `charting` skill, write it to
  `dependency-graph.html` in the chart folder, and do not open it. **Set `startCommand` to
  `/resume-massive <KEY>#{n}`** with the key filled in — never charting's `/charting {n}`,
  which would skip `/build-chart-ticket`, the review gate and this bookkeeping. This
  command's value wins over the skill's.

## 7. Which ending are you in

Nothing takeable, or the user called the map abandoned. Three possibilities, and the first and
last look identical until you check whether anything is still open.

**Stalled — nothing takeable, tickets still open.** Every one of them is waiting on somebody
else: a claim naming someone else, or a blocker that waits on one. A claim the operator left
on never counts. **This is not done, and never report it as finished.** Name
each waiting ticket, and who owns the thing it waits on. **That owner is the `Claim:`**, on it
or on its blocker, which is why step 4 writes one. Offer to open **one** `grilling` ticket —
*proceed without X, or wait?* — because answering that refills the frontier. On a yes: one
poster batch (`poster-batch-7.md`), then regenerate the picture.

**A handoff claim that has gone stale is the trigger for that grilling ticket**, a `task` the
operator holds included. Access asked for three weeks ago and still not granted is not a map
waiting patiently; it is a map that needs the question put to the human.

**Leave a stalled map unstamped and pickable.** The day somebody clears the blocker, it has
to be resumable.

**Abandoned — the destination turned out not to be worth reaching.** Only the human calls
this, at any point. It is a finished map and the cheapest outcome there is. Stamp it closed
the way step 8.7 describes, with `abandoned` and the reason, and skip the rest of the closing
sequence — there is nothing to review.

**Done — nothing takeable and nothing open.** Go to step 8.

## 8. The closing sequence

It runs in **rounds**, one round per session, and the map's Notes keep the count in one
`Closing round:` line. Read it first:

- **It ends in `clean`, whatever the number → no further review:** go to 8.5.
- **No such line → round 1:** start at 8.1. Do not skip step 2 because step 1 came back
  clean.
- **`Closing round: 1` → round 2:** start at 8.4.
- **`Closing round: 2` → no further review.** Say what `reviews/map-review.md` found, and put
  8.4's choice to the user again.

**The inputs.** `<TICKET-ID>` is the Notes' `Development ticket:` line, else `<KEY>`. The
repos are those with a `reviews/<repo>.md` (the `-release` files and `map-review.md` are not
such files). For each with an `origin`, dispatch
`@git-operator` with `git -C <repo> fetch origin`, then take its `<TICKET-ID>_*` branch that
is not merged, as `/build-chart-ticket` step 2 judges it. A repo with no such branch left gets
no release review: say so, to the user and to `@map-reviewer`.

**Before round 1, get one approval of the closing sequence's tiers**: each release-mode
`@release-reviewer` and `@map-reviewer` start at `heavy`, set as model and effort from that
row of the `dispatch-weight` ladder, each prompt carrying the `Dispatched:` line. Anything
above that, and any `deep` or `critical` tier, is called out in the same ask.

1. **One `@release-reviewer` per repo the map touched, release mode, in parallel, fresh
   contexts.** Its file describes release mode over a tag-to-tag delta. **Say explicitly in
   the prompt that the range is `origin/<main>..<branch>`** (`<main>..<branch>` with no
   `origin`), a branch and not a tag, and give it the output path `reviews/<repo>-release.md`
   in the chart folder.

2. **`@map-reviewer`**, once, after all of them finish. Give it the chart folder, and
   `<TICKET-ID>` as the ticket to fetch fresh. It judges the Destination and the ticket's
   acceptance criteria and writes `reviews/map-review.md`.

   **A reviewer that halts or returns no verdict**, in either round, ends the round
   unfinished: say what stopped it, write no round line, and end the session. The next run
   sends it again (`pass: resume N`; ask first).

3. **Clean** — `map-review.md` proposes no ticket and no release review says NO-GO → first
   record `Closing round: <n> — <date>, clean` in Notes (a map rewrite item,
   `poster-batch-8.md`), then go on to 8.5 in this session.

   **Findings → every finding becomes a new ticket.** You draft them as one poster batch
   (`poster-batch-8.md`): a `create ticket` item each, with the type `@map-reviewer` proposed
   (a NO-GO risk it proposed no ticket for gets a `grilling` one), and a map rewrite item that
   adds `Closing round: 1 — <date>, <n> tickets filed` to Notes. The frontier refills and
   **the map does not close.** That is charting's fog rule, not a special case. Regenerate the
   picture, as step 6 does, and **end the session**. The new tickets are walked one per
   session; when nothing is takeable and nothing is open again, this sequence starts at
   round 2.

   **On a no to that batch**, nothing posts and no round line is written. Ask whether to close
   the map with the findings open (→ 8.5, and the hand-back lists them), abandon it (→ step 7),
   or neither, which ends the session, and the next run does round 1 again.

4. **Round 2: one re-sweep of `@map-reviewer`, and only one**, at `heavy` or the tier the user
   names. It is a repeat: ask first (`dispatch-weight`, invariant 2), `pass: re-sweep 1`. Its
   prompt carries what 8.2 gives, and says the release reviews are from round 1 and the tickets
   built since are reviewed in `reviews/<repo>.md`.
   - Clean → record it as 8.3 does, then go on to 8.5.
   - It still finds something → first change the Notes line to
     `Closing round: 2 — <date>, still open` (a map rewrite item, `poster-batch-8.md`), then
     **stop and escalate to the human.** A third round means the map is wrong, not the code.
     Show the findings and ask which:
     - **close the map with them open** → 8.5, and the hand-back lists them;
     - **abandon it** → step 7;
     - **file them as tickets** (a `create ticket` item each, `poster-batch-8.md`) and walk
       them, with no further closing review. This choice is put again when nothing is
       takeable and nothing is open.

5. **Bank the memories.** **With no memory server installed, draft nothing and say so.**
   **Query memory for `<KEY>` first:** what this map already banked is not drafted again, and
   its id goes in the stamp. Aim for one. When one cannot hold the effort, write a **hub** plus **one per repo**, and
   cross-link them. Never one per ticket. Tag by functionality and lifecycle. **The ticket id
   goes in the title, the content or the keywords, never in a tag.** You draft;
   `@memory-writer` writes. Draft each entry into
   `<workspace>/.claude/handoffs/<KEY>/memory-batch.md` with every field the writer takes:
   `title`, `content`, `context`, `keywords`, `type` (`ruling`), `importance` (`9`), `tags`,
   `project_ids` (the one project, by id or name), `source_files` and, in a multi-repo
   workspace, `source_repo` (the folder name, under the workspace, of the repo the
   `source_files` are relative to; with none, the repo the memory is about). Give each entry of a
   hub-and-per-repo set a `key:`, listing the others in its `links:`. Show the user the exact
   text. On a yes, add the line `approved: yes — <who/when>` to the file and dispatch
   `@memory-writer` at `light` with that file's path. No yes → nothing is written.

   **A blocked entry** is re-drafted by you, never by the writer, then shown and approved
   again: write the file anew with only the blocked entries, naming the written ones by id.

6. **Hand `@map-reviewer`'s unproven criteria to `/test-ticket`**, as step 9's next command.
   Anything artifact-shaped — a field order, a timezone bucketing — was never provable by
   reading code, and the map must not claim it was.

7. **Stamp the map closed.** On a done map, **first copy the settled names** still in the map's
   Notes — drop the ones that died, invent none — into the `CLAUDE.md` of the repo each is
   about. They never go to memory. Show the lines; on a yes, dispatch general-purpose at
   `light`, with `tdd: not applicable — docs`: it writes only that `CLAUDE.md`, adds the lines
   it does not already hold, keeps every other line and runs no git. Then a second
   general-purpose at `light`, read-only, checks that the diff adds only the shown lines. A
   repo with no `CLAUDE.md` gets none: say so. No settled name → nothing to copy.

   Then write `State: closed` as the first line of `map.md`, with the date and the ending:

   ```markdown
   State: closed — done, <date>. Memories: <hub id>, <per-repo ids>.
   ```

   Fill the memory ids from `@memory-writer`'s return. Where none was written, the stamp says
   `Memories: none — <skipped|blocked>`. The stamp is inline when `map.md` is a local file: it
   is the session's own state. Where the adapter keeps the map as an issue, it is a poster
   batch (`poster-batch-9.md`) drafted now, after that return: one rewrite item for the stamp
   and one explicit `close #<map-id>` item.

   Do this last, and only here, then regenerate the picture once more so it shows the
   final state. Without it the folder is indistinguishable from a live map,
   and the next `/resume-massive` with no argument picks it up and tries to walk it.

   **Only `done` and `abandoned` get this stamp. A stalled map never does** — it is waiting on
   somebody, and the day their blocker clears it has to be pickable again.

## 9. Hand back

Every session ends with text the user pastes into the tracker themselves:

```
<what this session resolved — the gist, one line>
Takeable next: <ticket number and name>
Waiting on: <ticket — the thing, and who owns it>
Progress: <n> of <m> resolved.
```

The next command is `/resume-massive <KEY>`, the key alone, except where a ticket was left
mid-way: that one is `/resume-massive <KEY>#<NN>`.

**Then the `next-steps` block**, with the map's key and number filled in rather than a
placeholder. One block per ending. They need different next steps.

- **A ticket resolved, map still open** — the ticket closed and its gist, and
  `/resume-massive <KEY>` in a **fresh** session, because one ticket per session is what the
  map is sized for. Where it was the last open one, say that this next run is the closing
  review.
- **A decision filed** — the `grilling` ticket by name, which is the user's to answer, then
  `/resume-massive <KEY>`, fresh.
- **Mid-ticket** (a stopped build, a session out of room, a `task` still outstanding) — what
  is on disk, what the user does first, then `/resume-massive <KEY>#<NN>`, fresh.
- **Closing findings filed** — the new tickets by name, the review files by path, then
  `/resume-massive <KEY>`, fresh. Once they are all closed, the run after that is round 2.
- **Round 2 still open, not yet answered** — the three choices are the user's; next command
  none, answer here. A later `/resume-massive <KEY>` asks again.
- **Done** — the memory ids (or none, and why), the `State: closed` stamp, the review files by
  path, any findings left open, and every branch that stayed local
  (`git -C <repo> branch -r --contains <branch>` prints nothing): its push is theirs. Next
  command `/test-ticket <TICKET-ID>` for the unproven criteria, listed; none where
  `map-review.md` lists none.
- **Stalled** — **no command to run.** What the user chases today, and who owns it.
- **Abandoned** — nothing left to run, and where the record is.

Commit state belongs in it too, and it is two answers, not one: the chart folder, and the repo
branches this session touched. Settled names copied into a repo's `CLAUDE.md` are uncommitted:
name the file.

## When the session ends mid-ticket

**Post a progress comment on the ticket, and keep the claim** — a one-item poster batch
(`poster-batch-progress.md`) with no claim item, so the claim stays. Take this ending also when
`context-checkpoint` says `recommend-handoff`. The chart is the only durable surface left, and
keeping the claim is safe precisely because it was never a lock: the operator's own claim is
resumable. The next command is `/resume-massive <KEY>#<NN>`.

## Posting a batch

Every tracker write in this file is one item in a batch, one batch per step.

- **Draft it** into `<workspace>/.claude/handoffs/<KEY>/poster-batch-<step>.md`: one item per
  write — its intent, its target id, its exact text. Write the file anew each time, so no older
  `approved:` line carries over.
- **On a local-markdown tracker each item names its file path.** A `create ticket` item's path
  carries its number, one past the highest there has ever been, and its text is the whole
  ticket file.
- **An item that needs an id another item creates** — a ticket under the map, `Blocked by:
  #<new>` — gives the creator a `key: <name>` and writes `#{<name>}` where the id goes, in the
  later item's text or target. The creator comes first in the file. The poster fills every
  placeholder in the one run, in the tracker's reference form.
- **A batch that creates a map or ticket starts with `label` items**, one creating each label it
  applies that the tracker does not have yet (check once; GitHub refuses a label that does not
  exist). Each targets the repo, and its text is the adapter's label-create command, written out
  (GitHub: `gh label create "<name>" --repo <owner>/<repo>`). Where the adapter's `label` verb
  has no create step (Jira, GitLab, local files), the batch carries no such item.
- **Close only by an explicit item.** A close is its own item, `close #<id>`, naming the ticket
  by its literal id, and it sits in the batch you show and the user approves. No resolution
  comment, state edit or body rewrite closes a ticket, and the poster refuses one that tries.
- **Never delete.** To clear a ticket off the map, close it with a comment that says why, or
  rewrite its body. If a delete is truly wanted, say so and the user does it by hand.
- **On a shared tracker, and for any batch with a `close` item, show the batch first** — every
  item, exactly as it will post — and ask. On a yes, add the line `approved: yes — <who/when>`
  to the file. Then dispatch `@poster` at `light`, with the batch file's path and its folder.
- **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show the
  user the reason and the items under the last `## Unposted` of `poster.md`, to post by hand in
  file order. A `#{<name>}` still there takes the id `poster.md` lists for it, or that of the
  ticket they have just made for it, and they give you the new ids. **Once they say they pasted
  it, read the tracker back yourself** — a gate read, inline — for each item's text or state.
  All there → go on as after `done`. Otherwise say what is missing and stop. **Before drafting
  a comment for a ticket, read its comments** and leave out what is already there: an earlier
  hand-post can stop half-way.
- **If a batch fails part-way**, read `poster.md` in the batch's folder. Re-draft only the
  items under its last `## Unposted`, with the real ids in place of any placeholder whose
  creator posted. That is a new payload, shown again and asked again where the first rule asks.
  Never send the same batch twice, and never change an item's text to get it through.
- **`partial` with nothing under `## Unposted`** means the stored text or state differs from
  what was sent. Show the user its `stopped at:` line and stop.

## Git, whenever you touch it

- Every git change you make goes to `@git-operator` with an exact command list: the repo path,
  the expected starting branch, the ordered commands, the commit message file's path when the
  list commits, and the handoff folder for `git-operator.md`.
- Push only where the allowlist permits; never merge; never push the trunk; never stage
  AI-infra files.
- Read-only reads (current branch, sha, `log`, `diff --stat`, `config user.name`) are the
  session's own.
