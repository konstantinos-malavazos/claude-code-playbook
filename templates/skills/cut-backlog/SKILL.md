---
name: cut-backlog
description: >-
  Cut a closed charting map into an ordered backlog of work units — one ticket per thing
  the app can now do, traced back to the smallest version, shown on a board you approve,
  then created in the tracker all at once. Use when charting has closed and the repo is
  scaffolded, or the user says "cut the backlog" / "turn the map into tickets" / "what do
  I build first". NOT for a map that is still open, and NOT for adding one ticket to a
  backlog that already exists.
disable-model-invocation: true
---

# Cutting — one ticket per thing the app can now do

This is **stage 4** of the solo path, and the last one. Everything has been decided and the
repo is real. You turn one sentence into a backlog, hand it over, and stop.

> The stage is **cutting**. The artifact is **the backlog**. They never share a name.

> Prior art: `/to-spec` and `/to-tickets`. This is a re-derivation, not a copy, and it is
> **one command, not two**.

**Decide nothing.** Every choice this stage needs was made in charting. **Nothing on the map
is reopened here** — if cutting turns up a decision that was wrong, say so and stop. That is
the backwards step, it is one deliberate step, and it is the human's to take. It is never a
judgement you make while writing tickets.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the three-precondition check, the map read (one whole-graph fetch over the map's children), the handover-task lookup, the board and its edit loop, the poster-batch draft and gate, the whole-graph fetch over the new ids, the picture file, the checkpoint line.
Dispatched in this flow: tracker writes (every unit, mark blocked, the handover close) → @poster, code questions → @serena-lookup, a missing `.gitignore` line → general-purpose (a light writer). Anything not listed inline is a dispatch.

## Before the first step

Three things must already exist. Check all three before cutting anything.

| | Where it comes from | If it is missing |
|---|---|---|
| **The smallest version** — one sentence | the map's Notes, written by the kill gate in stage 1 | **Stop.** It is the source of every unit. Without it you will cut from the decisions, which is the one thing this stage must not do. |
| **A closed map** — done, not abandoned. On a local-markdown tracker that is line 1 of `map.md` reading `State: closed — done, <date>` | charting, stage 2 | **Stop.** Constraints are copied out of it, and copying is only safe while one of the two copies cannot change. |
| **A scaffolded repo** | the bootstrap, stage 3 | **Stop.** Tickets written against an empty repo name paths that do not exist. |

**Do not fill a gap by writing the sentence yourself.** A missing smallest version is not an
invitation to summarise the map into one. Say which of the three is missing and stop.

## Talk to the tracker in verbs, never in commands

Cutting never names a tracker and never writes a raw CLI call. It states an intent in the
contract's vocabulary, and the one installed adapter doc at `~/.claude/tracker.md` answers
it. One tracker in context, never four.

The verbs this stage uses: **create · read · list · close · mark blocked**, and the composed
**whole graph**. Nothing here branches on which tracker is underneath, but for the file paths
a local-markdown batch names (step 6). Where a tracker lacks a verb natively the adapter fakes
it, and you are never told.

## The seven steps

In order. Each one needs something the one before it produced.

| # | Step |
|---|---|
| 1 | Read the smallest version out of the map |
| 2 | Cut the units |
| 3 | Order them, and write each dependency down |
| 4 | Trace every unit to a phrase |
| 5 | **Render the board and stop** |
| 6 | Create every ticket at once |
| 7 | Generate the picture |

### 1 — Read the smallest version out of the map

Read the map. The **Notes** hold one sentence: *"add a habit and tick it off each day, on
my phone."* That sentence is the source of every unit.

Then read the closed decisions the same way, and read them as **constraints**:

| | Says | What you do with it |
|---|---|---|
| **The smallest version** | **What.** | Cut units from it. |
| **The map's decisions** | **How**, and **what not to do**. | Bind units with them. Never cut a unit from one. |

**Decisions do not convert into work.** *"Seam item 4 becomes two branches"* is not something
anyone can build. If you find yourself turning a decision into a ticket, you are cutting from
the wrong artifact. Go back to the sentence.

### 2 — Cut the units

> **One unit = one thing the app can now do, all the way through the layers it needs.**

**Plumbing-only units are forbidden.** Plumbing rides inside the first unit that needs it.

| Candidate | Unit? |
|---|---|
| *Add a habit* | **Yes** — a screen, a write, a row. It carries whatever schema it needs. |
| *Tick a habit off for today* | **Yes** — and it needs the one above first. |
| *Set up the SQLite schema* | **No.** Nothing to run at the end. |
| *Wire up navigation* | **No.** Same reason. |

The test is the end of the ticket, not the start: **when this is done, what can the app do
that it could not do before?** If the answer is *"nothing yet, but the next one will be
easier"*, it is not a unit.

**Do not apply the pipeline's usual size bar**: *touches 2+ files, or needs a decision the
codebase does not encode.* On a day-one repo it returns *yes* to everything, and a bar that
cannot return *no* is not a bar. The rule above is this stage's own.

### 3 — Order them, and write each dependency down

Order is a **fact about the work** — *"tick a habit off"* cannot come before *"add a
habit"* — so it is recorded, never implied by position in a list.

> **Each real dependency is a plain line in the unit's body: `needs <ref> first`, the id in
> the tracker's reference form — `needs #6 first` on GitHub.**
> **That line is the truth.** Everything else is a picture of it.

Only real ones. *Would be nicer to do this first* is not a dependency; **cannot be built
until that exists** is.

The line names **which ticket**, never whether that ticket is finished — open-or-closed is
looked up live, every time.

### 4 — Trace every unit to a phrase

> **Every unit points at the phrase in the smallest version it comes from. A unit that
> points at nothing is flagged on the board.**

This is the scope check, and it is a **trace, not a count**. Do not brake on the number of
units — the count *is* the number of things the app can do, which the sentence already pins.

**You do not resolve a flag.** Carry it to the board and let the human choose:

| Choice | What it means |
|---|---|
| **Cut it** | Scope that crept in during charting. It was never in the first version. |
| **Update the sentence** | The first version really did grow — said **out loud**, and changed on purpose. |

Silently keeping a flagged unit is the one option that is not available — to them or to you.

### 5 — Render the board, and stop

Render the whole backlog on screen. **Nothing is written to the tracker yet.**

```markdown
## The backlog — 4 units

Smallest version: "add a habit and tick it off each day, on my phone"

| # | What you can do when it is done | Needs | Traces to |
|---|---|---|---|
| 1 | Add a habit — name it, save it, see it in the list | — | "add a habit" |
| 2 | Tick a habit off for today | 1 | "tick it off each day" |
| 3 | Reopen the app and still see the last few days | 1, 2 | "each day" |
| 4 | Archive a habit without losing its history | 1 | **⚠ nothing** |

**⚠ Unit 4 traces to no phrase.** Cut it, or change the sentence out loud.

Reorder · merge · split · drop · rewrite. Nothing exists in the tracker yet.
Approving this also closes #14 "Run /cut-backlog (fresh session)".
```

**The numbers are board positions, not ticket ids.** No ids exist until step 6, and saying
otherwise invites the human to reference a number that will not survive.

**Before rendering, look for an open task titled exactly Run /cut-backlog (fresh session)** —
the bootstrap opened it when it went green. If there is one, the board's last line names it,
by id and title, as closing on approval, so approving the board approves that close. If there
is none, the board carries no such line: carry on.

> **This is a hard stop, and it is deliberate.** Do not create anything, do not create the
> first one *"to get started"*, and do not treat a nod at the plan as approval of the board.
> Wait for it.

Editing a board is free; editing a dozen filed issues is a dozen edits and a re-order. And
**the tracker is a surface you write to only after agreeing what belongs on it** — however
private it is.

Loop here as long as the human keeps editing. Re-render the whole board after each change,
including the traces. A merge or a split changes what points at what.

### 6 — Create every ticket at once

On approval, draft **one poster batch** (`orchestrator-mode`, Where work goes) into
`<workspace>/.claude/handoffs/cut-backlog/poster-batch-6.md`, writing the file anew, and
dispatch @poster at `light`, with the batch file's path and its folder. It holds one item per
unit (create ticket), one item per `needs …` line (mark blocked), and last, where the board
named a handover task, the item that closes it. Each item is one write: its intent, its target
and its exact text.

**Whether the board approval is enough depends on the tracker**, and the adapter says which
kind it is:

- **Private:** the board approval is the payload approval. Add the line
  `approved: yes — <who/when>` to the file yourself and dispatch, with no further check-in.
- **Shared** (a public repo counts): show the batch exactly as it will post, ask, and add the
  line only on a yes. The poster refuses a batch without it.

**On a local-markdown tracker** each item names its file path. A unit's file goes in `issues/`
beside the product's `map.md`, its number one past the highest there has ever been in that
folder, and the create item's text is the whole ticket file. No file there can be unlinked
from the map: the map's `State: closed` line is what keeps the units from reading as its open
children.

Three rules about *what* you create:

- **Standalone, never children of the map.** Charting's frontier query asks *which children
  of the map are open?*. Work units filed as children turn that query into a list of jobs,
  and a closed map with a dozen open children reads as a map that never finished.
- **In dependency order, with placeholders for the ids not yet created.** Every blocker
  comes before the thing it blocks. Each unit's item declares `key: unit-<board number>`, and
  a body that needs another unit writes `needs #{unit-<n>} first`, naming a unit placed
  earlier in the file. The poster fills every placeholder in the one run, in the tracker's
  reference form (`needs #{unit-1} first` posts as `needs #6 first` on GitHub). No unit needs
  a second pass, and no second batch.
- **The handover close is an explicit item.** `close #<id>` names the handover task by its
  literal id, the one the board named. No pull request will close it, so nothing else does.
  The poster closes nothing without that item, and never deletes.

**The new ids come from the `keys:` line the poster returns**, the key-to-id map in
`poster.md`. On `done`, go on to step 7.

- **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show the
  user the reason and the items under the last `## Unposted` of `poster.md`, to post by hand in
  file order. A `#{<name>}` still there takes the id `poster.md` lists for it, or that of the
  ticket they have just made for it, and they give you the new ids. **Once they say they pasted
  it, read the tracker back yourself** — a gate read, inline — for each item's text or state.
  All there → go on as after `done`. Otherwise say what is missing, make no further tracker
  write, and end with the `next-steps` block naming it.
- **If the batch fails part-way**, read `poster.md` in the batch's folder. Re-draft only the
  items under its last `## Unposted`, with the real ids in place of any placeholder whose
  creator posted. That is a new payload: on a shared tracker show it again and ask again.
  Never send the same batch twice, and never change an item's text to get it through.
- **`partial` with nothing under `## Unposted`** means the stored text or state differs from
  what was sent. Show the user its `stopped at:` line, make no further tracker write, and end
  with the `next-steps` block naming it.

Each ticket carries five things. Board unit 2, as it posts on GitHub once board unit 1 has been
created as `#6` (the draft carries `needs #{unit-1} first`):

**Title:** `Tick a habit off for today`

```markdown
Tick today's box on a habit, and see it stay ticked.

needs #6 first

## Constraints

- Storage on device, SQLite. No network calls.
- One screen; no navigation stack.

---
Where this came from
- From map #1 — habit tracker
- Storage on device, SQLite — decision #7
- Single screen — decision #11
```

| | |
|---|---|
| **The title** | the unit, short |
| **What you can do when it is done** | one sentence, first line |
| **The dependency line** | `needs <ref> first`, or nothing |
| **The constraints, copied in** | the decisions that bind **this** unit |
| **`Where this came from`, at the bottom** | the map, and which decision each constraint came from |

**The constraints are copied, not linked**, because `@ticket-analyzer` reads the ticket and
nothing else — a link to decision #7 is a door it never opens. Copying is safe here and
nowhere else on this path: the map is **closed and frozen** before this stage runs, so only
one of the two copies can still change.

**The trace section sits below the rule** because everything above it is working content the
analyzer acts on. It earns its place by making a copied constraint **falsifiable** — without
it, *"Storage: SQLite"* is either a decision or a typo and nothing on the page says which.

**One line, `From map #N`, and no parent link** — `N` is the map issue's number, found by
its `:map` label; in this fresh repo it is `#1`. A local-markdown map has no number: the line
reads `From map <effort-slug>`, the name of the folder holding `map.md`. The history stays
recoverable; the map's tooling still does not see them.

A single work ticket can also come from [the feature gate](../add-feature/SKILL.md) rather
than a map. It has the same five parts, and its trace line reads `From feature #N — <name>`.

### 7 — Generate the picture

Two representations, both derived from the body lines you just wrote, and neither of them the
truth.

**Each dependency is recorded with *mark blocked*.** One item per `needs …` line, already in
step 6's batch with placeholders in its target, so nothing here posts again. What the
adapter does with it — a native edge, a fallback — is not your business and you are not told.

Then draw it:

> **Ask for the whole graph over the units you just created, fill the data slot in
> `~/.claude/dependency-graph.html`, write it to `.claude/dependency-graph.html`, ensure
> `.claude/*` (not `.claude/`) is in the repo's `.gitignore` **with `!.claude/agents/` and
> `!.claude/skills/` beside it**, and print the page's path for the user to open. Set the
> slot's `startCommand` to `/start-ticket {n}`, with your tracker's key prefix where ids carry
> one (`/start-ticket ABC-{n}`).**

The page's own header comment carries the data-slot schema and the two rules that fail
silently. Read them there.

Five things about a backlog in particular:

- **Name the units when you ask.** *The whole graph* takes two scopings — the children of a
  parent, **or a named set of tickets** — and a backlog has no parent, which is step 6's
  whole point. Ask for the graph over **the ids in hand**. That is the contract's second
  scoping, not a workaround for a gap in it.
- **Ask the tracker even though you already hold every field. A fetch is a read-back.** Drawn
  from the session's notes the picture shows what you *meant* to create. Drawn from the
  tracker it shows what **landed**. Let the fourth create of four fail and the remembered
  picture still draws four boxes while the fetched one draws three.
- **Nothing regenerates it on close.** No flow closes a backlog ticket — `/start-ticket`
  writes nothing to the tracker, and a unit closes when its branch merges or by hand. So this
  page is current as of the cut, or the last time someone asked for it. Say so when you
  hand it over: after a merge, ask for the picture again. The *generated at* stamp shows
  its age.
- **It gets the legend only.** The sidebar's *Not yet specified* and *Out of scope* sections
  belong to a map. The page omits them when they are absent — nothing to configure.
- **The `blockedBy` *edges* come from the ticket bodies. The *states* on them come from the
  tracker.** Which unit needs which is a `needs …` line you wrote, and the page does not
  care who derived it. That is the data slot doing its job, and it is what keeps the body
  the truth. But each blocker also carries `"state"`, and a body line cannot know that: it
  is a sentence, not a reading. Take it from the graph you just fetched. Here every unit is
  minutes old and every state is `open`, which is exactly why this is easy to fill in from
  memory and be right, until someone regenerates the picture later and is quietly wrong.

## Where you stop

Four stops, and none of them is a failure of the stage:

| You stop when | And you say |
|---|---|
| The board is rendered | nothing more. It is the human's turn, however obvious the next edit looks |
| A unit traces to nothing | which unit, and that the choice is cut-it or change-the-sentence |
| One of the three inputs is missing | which one, and which stage has not finished |
| Something genuinely needs deciding | what it is, and that reopening the map is the backwards step and the human's call |

## Stop condition

**The stage is done when the tickets exist, they are ordered, and the human has approved
them.** That is seam **item 6** — the last of the eight to come true, not the eighth — and
the solo path stops there.

Everything after this is the shared pipeline. Do not start the first ticket. Hand over to
`/start-ticket` and stop.

**Then the `next-steps` block.** The ticket ids you created and the id of the **first unit in
order**; what is left uncommitted — nothing where the tickets are on a hosted tracker, since
this stage writes to the tracker and not to the repo, but name the `.gitignore` line if you had
it added, and on a local-markdown tracker the new and changed ticket files; `/start-ticket`
with that first id filled in; and a fresh session, because a work unit is sized to one.
