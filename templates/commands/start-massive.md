---
description: Chart a tracker effort too big for one session into a local map of small tickets, then STOP. Sweeps context once, grills breadth-first, writes the chart folder, authors one final commit message per repo, asks before firing research agents and records what they find. Does not implement and does not claim the first ticket.
argument-hint: <TICKET-ID>
disable-model-invocation: true
---

# Start Massive — $ARGUMENTS

Chart `$ARGUMENTS` into a map. **This session charts and stops.** It writes no product code,
creates no branch, and does not claim the first ticket.

**After step 0, load the `charting` skill and read your installed tracker adapter.**
Charting owns the method. The adapter owns what each verb means on disk. This file only binds
them to your workspace. Where they disagree with something below, they win. The exception is
the three hard rules, which nothing overrides:

- **Zero tracker writes.** The development ticket is read-only, always. The session ends with
  text for you to paste. Writing the chart is a **map write** and is not the same act. A map
  write goes through `@poster` like every tracker write; this session drafts it.
- **Chart state lives where the adapter says**, never in the handoffs directory — that
  is scratch space you clear by hand, and a map runs for weeks.
- **Never modify `/start-ticket`, `/resume-ticket`, `/fix-ticket`, `/test-ticket`** or any
  agent they use. This flow borrows those agents. It does not edit them.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the guard's map lookup, the ticket fetch, the destination and grilling interviews, the research-tier ask, the map and whole-graph reads, the label check, a ticket's comments before a draft, poster-batch drafts and gates, the read-back of a hand-posted batch, the picture file, the paste-in text, the checkpoint line.
Dispatched in this flow: the context sweep → @context-gatherer, research → the research agents the `research` skill describes, tracker writes (map, tickets, edges, research results) → @poster. Anything not listed inline is a dispatch.

## Every dispatch
Set model and effort from its tier's one ladder row, and put the `Dispatched:` line, as the
`dispatch-weight` skill defines it, in its prompt, to be copied as its handoff's first line.
The `pass:` values of this flow:
- `resume N` — an agent sent again for new input, a re-drafted batch included, or after a run
  that ended with no result.
- `continue N` — the rest of a part whose agent ran out of room.
- `initial` — every other dispatch, a new batch included.

## Guard — never chart over a map

**The chart folder** for this effort is `<workspace>/.claude/charts/$ARGUMENTS/`, on every
tracker. `context.md`, `research/`, `reviews/` and the picture live in it, and on a
local-markdown tracker `map.md` and `issues/` too.

**Look for a map, not for the folder:** `map.md` in the chart folder or, where the adapter
keeps the map on a hosted tracker, a map issue for `$ARGUMENTS`, open or closed.

- **A map batch that did not post in full** — `poster.md` in
  `<workspace>/.claude/handoffs/$ARGUMENTS/` lists items of it under `## Unposted` that the
  tracker still does not hold → offer to post them. On a yes, draft just those into
  `poster-batch-6.md`, as *Posting a batch* says for a batch that failed part-way, then read
  this guard again. On a no, the bullets below apply.
- **A map with tickets under it** → **stop and say so.** This effort is already charted, and
  `/resume-massive $ARGUMENTS` walks it. Never chart over an existing map.
- **A map with no ticket under it** → an earlier run stopped part-way through posting. Stop
  and say so: that map must not be walked. The user removes it by hand (delete `map.md`, or
  close the map issue and take its label off), then runs this again.
- **No map, but the folder is there** → an earlier run stopped before the map posted. Carry on
  in it: step 3 writes `context.md` over.

## 1. Read the ticket, fresh

Fetch `$ARGUMENTS` from the tracker, read-only. It is normally the development ticket, and
then it is the only id in play: it names the chart folder, and every branch and commit on
this map carries it.

If you charted something else — an epic, say — ask which development ticket the commits carry
and record it in the map's Notes as `Development ticket: <id>`. Nothing else changes.

A ticket this size usually already holds a proto-map in its body. Say which section you are
reading as which part of the map, and let the user correct you:

| Ticket section | Becomes |
|---|---|
| Purpose / background | the **Destination**, once the user agrees to it |
| Open questions | candidate **decision tickets** |
| Out of scope | **Out of scope**, verbatim |
| Acceptance criteria | **not charted.** `@map-reviewer` re-fetches them at close — the map never caches them, and a ticket that quotes one has cached it |

## 2. Name the destination

Settle it with the user before a single ticket exists — it fixes the scope, so everything
downstream depends on it. One or two lines. Do not proceed on a destination you inferred and
the user has not confirmed.

## 3. Sweep the context once

Invoke `@context-gatherer` scoped to the **destination**, not to a ticket, at tier
`standard`. Run the `check-code` skill's short check first, and put its Environment block and
the `## Dispatch paragraph` of the `code-access` skill in the prompt. This flow has no
`ticket-analyzer.md`, so **the brief says not to look for one, and carries**:

- `$ARGUMENTS`, the destination as the user confirmed it, and the ticket's topic terms and
  open questions;
- **the repos to sweep**, each with its path: the ones the ticket names. Where it names none,
  ask the user. On route C, start each one's server first;
- **a second output:** also write a copy to `<chart folder>/context.md`, headed by the stamp
  below.

A gatherer that returns `HALTED` or `blocked` → say why and stop; a later run of this command
carries on from here. If its `## Stale memories` section is not `none`, relay its warning line
to the user verbatim and carry on; a stale memory does not stop the flow.

It writes to the handoffs directory, which is hardcoded in that agent and which you do not
edit. The prompt adds the second output; the agent file stays as it is. The handoffs are
scratch space and never a durable store, so the chart-folder copy is the one that lasts. The
stamp, as the first line:

```markdown
> **Swept:** <date>, at chart time, scoped to the destination.
> Older than your memory-refresh cadence? Refresh the destination layer before trusting it.
```

Every later session reads this file instead of re-sweeping. That is the point of it, and it
is the step most easily skipped without anything appearing to break.

## 4. Grill breadth-first

Load the `grilling` skill. Fan out across the whole space rather than deep on one thread:
what has to be decided, what could be started today, what nobody knows yet.

Charting's no-fog exit applies, and on this path the fallback is named: `/start-ticket`.

## 5. Write the map

Draft `map.md`, in the charting skill's shape, as the first item after any `label` items in the
step 5-6 poster batch, with `key: map`. Its title names `$ARGUMENTS`, which is how the guard finds a hosted map.
Nothing posts until the end of step 6. Three things this binding adds to **Notes**:

- **One final commit message per repo the map will touch**, in your `commit-conventions`
  format. These are authored **now**, at chart time, because one branch per repo carries one
  commit, and a child's planner runs days before its siblings exist, so it cannot describe
  their work. A repo whose first make ticket only graduates out of the fog later has no
  message here; the walker asks for one when that happens.
- **`Development ticket: <id>`**, only when the map's own key is not that ticket. Omit it
  otherwise. The folder name already is the id.
- **Any term the grilling found contested — or that a newcomer would read wrong**, settled,
  one line each. Notes is the *first* home, not the last: charting's *One name per thing*
  graduates what survives the tail prune into the repo's `CLAUDE.md`. On this path that file
  already exists, so the copy happens as the map closes, into the repo the name is about.

The commit messages do **not** create branches. The first make ticket for a repo creates it.

## 6. Write the tickets, then wire the edges

One ticket per question, per charting's fog-or-ticket test, each its own item in the same
batch. Type comes from its table, and for the makes the label **is** the dispatch:
`make:<layer>` → `@<layer>-specialist`, where the layers are the implementation chain in the
repo's `CLAUDE.md`. Nobody decides afterwards.

Each ticket is an item with its own `key:` and its target set to `#{map}`. Each `Blocked by:`
edge is a later item in the same batch that names the two tickets it joins by `#{<key>}`, so
the poster fills the ids in, in the one run. Cross-layer ordering is expressed here as
blocking edges, never as a hardcoded chain, because on a given map it often is not one.

**Then post the batch** (`poster-batch-6.md`, under *Posting a batch* below). It carries no
`close` item. Where it did not post in full, say what is and is not on the map, and take
steps 7 and 8 only for what is there.

## 7. Ask before firing research agents

No research ticket → go to step 8.

**Ask once.** List the research tickets, each with its tier. Each agent spends a background
context, and the tier is what it costs: research agents start at `standard`, set as model and
effort from that row of the `dispatch-weight` ladder. Anything `deep` or `critical` is called
out. No yes → no agent; go to step 8.

**A research ticket is never claimed**, on any tracker: a hosted tracker takes only real users
as assignees. It stays open until its result is recorded, so a second session could start the
same one. That is accepted; add no other lock.

**On a yes, dispatch one background agent per ticket**, carrying the `Dispatched:` line, with the
`research` skill's discipline in its prompt: primary sources, cite every claim, and a
negative result is a result. Findings go to `research/<NN>-<slug>.md` in the chart folder.
**The agent posts nothing to the tracker:** its prompt says so, and asks for a one-line gist
and that path back.

**State the role in one line as you dispatch** — a cold searcher answering this one
ticket's question — alongside the skill just named. That pair is the persona, and it is why
no agent template is written for this dispatch.

**You spawned them, so you own checking on them** — at each multiple of its stated
expectation, not once at the end. Keep the turn while they run: go to step 8 only once each
research agent's report has been dealt with as below, or the agent has been reported as
overrun. An overrun agent is never re-dispatched without asking. A session that stops early
can take its background agents with it.

### Record each report

One batch per report (`poster-batch-7-result.md`), recorded as `/resume-massive` records a
resolved ticket, items in this order:

1. the resolution comment: the gist on line one, then the findings path, never the findings
   pasted in;
2. a `close #<id>` item naming the ticket by its literal id;
3. the `Decisions so far` rewrite: ask for *the whole graph*, take every **closed** ticket's
   first line plus this ticket's own gist, in number order, and rewrite the section whole,
   from a fresh read of the map.

Once that has posted, and where the result sharpens a fog patch or invalidates a ticket,
update the edges as one more batch (`poster-batch-7-edges.md`): a `create ticket` item for
what is now sharp, a `close #<id>` item and a comment saying why for a ticket ruled out, and
one map rewrite item, drafted after re-reading the map, that deletes the graduated patch and
adds any *Out of scope* line. A new make in a repo Notes gives no commit message: ask the
user for one and add it in that item. Start nothing on a ticket this creates.

An agent that returned no findings file, or overran, gets no batch: its ticket stays open,
for `/resume-massive` to take. A batch the user turns down posts nothing: the findings file
stays, and `/resume-massive` records it from there.

## 8. Stop, and hand back

Print, for the user to paste into the tracker themselves:

```
Charted as <n> tickets under <destination, one line>.
Resolved already: <research ticket — gist, or none>.
Research still open: <ticket — why, or none>.
Takeable now: <the frontier, asked of the adapter now, by number and name>.
Blocked on someone else: <ticket — who owns the blocker>.
Not yet specified: <one line each>.
```

If the page template is installed at `~/.claude/dependency-graph.html`, write the picture
to `dependency-graph.html` in the chart folder, after the research records, with
`startCommand` set to `/resume-massive $ARGUMENTS#{n}` — the rules are `/resume-massive`
step 6's, and they win over the `charting` skill's `/charting {n}`. Do not open it unless
asked.

Then say the next command is `/resume-massive $ARGUMENTS` — or, where the map batch did not
post in full, `/start-massive $ARGUMENTS` again, which offers to post the rest — and **stop**.

**Close with the `next-steps` block**, after that paste-in text and never instead of it. It
carries the two things the text above cannot: the chart folder's path and whether it is
committed — this command writes files, so answer it — and that the next command runs in a
**fresh** session, because one ticket per session is what the map is sized for.

## Posting a batch

Every tracker write in this file is one item in a batch.

- **Draft it** into `<workspace>/.claude/handoffs/$ARGUMENTS/`, under the file name its step
  gives: one item per write — its intent, its target, its exact text. **Write the file anew
  each time, and send `@poster` only a file this session wrote.** `/resume-massive` uses the
  same folder and some of the same names, so no older `approved:` line may carry over.
- **On a local-markdown tracker each item names its file path:** the map is
  `<chart folder>/map.md`, a ticket `<chart folder>/issues/NN-<slug>.md`. A `create ticket`
  item's path carries its number, one past the highest there has ever been (a new map starts
  at `01`), and its text is the whole ticket file.
- **An item that needs an id another item creates** gives the creator a `key: <name>` and
  writes `#{<name>}` where the id goes, in the later item's text or target. The creator comes
  first in the file. The poster fills every placeholder in the one run, in the tracker's
  reference form.
- **A batch that creates a map or ticket starts with `label` items**, one creating each label it
  applies that the tracker does not have yet (check once; GitHub refuses a label that does not
  exist). Each targets the repo, and its text is the adapter's label-create command, written out
  (GitHub: `gh label create "<name>" --repo <owner>/<repo>`). Where the adapter's `label` verb
  has no create step (Jira, GitLab, local files), the batch carries no such item.
- **Close only by an explicit `close #<id>` item**, naming the ticket by its literal id.
  **Never delete.**
- **On a shared tracker, and for any batch with a `close` item, show the batch first** — every
  item, exactly as it will post — and ask. On a yes, add the line `approved: yes — <who/when>`
  to the file. Then dispatch `@poster` at `light`, with the batch file's path and its folder.
- **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show the
  user the reason and the items under the last `## Unposted` of `poster.md`, to post by hand in
  file order. A `#{<name>}` still there takes the id `poster.md` lists for it, or that of the
  ticket they have just made for it, and they give you the new ids. **Once they say they pasted
  it, read the tracker back yourself** — a gate read, inline — for each item's text or state.
  All there → go on as after `done`. Otherwise say what is missing, make no further write, and
  hand back by step 8 once no research agent is still running. **Before drafting a comment for
  a ticket, read its comments** and leave out what is already there: an earlier hand-post can
  stop half-way.
- **If a batch fails part-way**, read `poster.md` in the batch's folder. Re-draft only the
  items under its last `## Unposted`, with the real ids in place of any placeholder whose
  creator posted. That is a new payload, shown again and asked again where the rule above
  asks. Never send the same batch twice, and never change an item's text to get it through.
- **`partial` with nothing under `## Unposted`** means the stored text or state differs from
  what was sent. Show the user its `stopped at:` line, make no further write, and hand back
  by step 8 once no research agent is still running.
