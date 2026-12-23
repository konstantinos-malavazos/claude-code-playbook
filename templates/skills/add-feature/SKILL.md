---
name: add-feature
description: >-
  Put one feature for a product that already exists through a gate, and come out with a
  verdict and a route — build it, or record why not. Runs the seam checks read-only, asks
  six questions one at a time, sends cold lookups inward through Serena and outward through
  /research, applies two hard kills, and routes a build by fog, never by size: onto the open
  map, into one work ticket, or into a small map. Use when the user says "add a feature",
  "should I build this feature", or "I want X in my app". NOT for a raw idea with no repo
  (/pitch), a project that is not at the seam or wants a new destination (/adopt), or work
  that already has a ticket (/start-ticket).
---

# Add feature — the burden of proof is on the feature

The user makes the case for the feature. The product does not owe it a place.

This is the solo path's way back in from the far side of the seam. A product that passes
the seam gets an idea for one more thing, and this answers *does this belong in it, and
how does it enter?* It ends in a verdict — **build** or **kill** — and, on build, a route.

> The stage is **the feature gate**. The skill is **`/add-feature`**. The output is a
> **verdict** plus a **route**. Three names, never merged.

The stage itself is described in
[`docs/solo/10-the-feature-gate.md`](../../../docs/solo/10-the-feature-gate.md). This file
is how to run it.

**Worked example, used throughout:** a game prototype that passes the seam. The user wants
a **daily challenge** — one generated level a day, the same for everybody.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the closed `:feature` search, the open-map search, the destination read, the Serena-verdict read, seam check 6, the label check, the six questions, reading the lookup reports, the build-or-kill ask, the poster-batch draft and gate, the read-back of a hand-posted batch, the checkpoint line.
Dispatched in this flow: the seam checks → the seam checker (general-purpose, defined in the `bootstrap` skill), code questions → @serena-lookup (a general-purpose reader where the Serena verdict is *no*), the run that settles hard kill 2 → general-purpose (read-only), the outward search → the research agents the `research` skill describes, tracker writes → @poster. Anything not listed inline is a dispatch.

This gate changes no code and no doc, so its review is your yes to the batch and the poster's
read-back.

This run's files go in `<workspace>/.claude/handoffs/add-feature-<project>/`, where
`<project>` is the repo folder's name: `seam-report.md`, `research.md` (the outward search),
`poster-batch.md` and `poster.md`.

## Before the first question

**Search the closed `<LABEL-PREFIX>:feature` issues.** Every verdict this gate ever gave is
one of them. Use the adapter's *list*, then *read* the ones whose title is close enough that
the user would recognise it. Do this before the seam check, so a repeat is named first.

If this feature has been through the gate before, say so **before** question zero, and say
which kind of verdict it got:

| Found as | What you do |
|---|---|
| **killed** | Name it, quote the recorded reason, and ask what is different now. Do not refuse to run; past-you is allowed to be wrong. But the burden just went up. |
| **rerouted** | It was off-destination last time. Ask whether `/adopt` has since moved the destination. If not, the answer has not changed. |
| **built** | Point at the work ticket or map it routed to. The user may have forgotten. Stop and check before doing anything else. |

Nothing found is the normal case. Carry on.

## The seam check — read-only

The seam has eight checks
([`docs/solo/01-the-solo-path.md`](../../../docs/solo/01-the-solo-path.md#the-seam--where-the-solo-path-stops)).
**Change nothing.** This gate judges features for a product that is set up. It never sets one
up.

**Dispatch the seam checker** (the `bootstrap` skill's definition), with this run's handoff
folder, on seven of them: 1, the stack is named; 2, the stub builds and runs (here, the code
as it stands); 3, the layer chain and the settled names are declared; 4, Serena matches the verdict; 5, the tracker
adapter matches this project; 7, the two memories exist; 8, the layer specialists exist. A row
it reports as `skipped` counts as holding.

**Check 6, the backlog exists, you read yourself** — a tracker read, inline. It holds when at
least one work ticket, open or closed, carries a `From map #N` line (on a local-markdown
tracker, `From map <effort-slug>`) under *Where this came from*: `/cut-backlog` writes that line
only on a board you approved.

Then look for an open `<LABEL-PREFIX>:map` issue, found by its label.

| Seam | Open map | What you do |
|---|---|---|
| all eight hold | either | carry on to question zero |
| any check fails | **none** | **Stop.** Name each failing check, by number and name. Say: *"This project is not at the seam, so a feature has nowhere to land. Run `/adopt` — it decides where the project enters."* |
| any check fails | **yes** | **Stop.** Name each failing check. Say: *"This project is on the solo path but not at the seam yet. Finish charting first — map #N is still open."* |

**`/add-feature` never repairs setup.** Not a missing memory, not a missing specialist, not
one line of `CLAUDE.md`. Each fix belongs to the stage that owns it, and a gate that patches
its own precondition has stopped being a gate.

## The six questions

**One at a time. Wait for each answer.** The rhythm is
[grilling's](../grilling/SKILL.md#running-the-round): post the whole numbered list once,
then ask each in its own turn, in its ~8-line format. Do not batch them, do not present
them as a form, and do not answer any of the human-owned ones yourself.

| # | Question | Who answers | Spawns an agent |
|---|---|---|---|
| 0 | **Does it move the product toward its destination?** | human | no |
| 1 | What is it, and which of the product's users want it? | human | no |
| 2 | Does it already exist? | `@serena-lookup` inward, `/research` outward | **yes — both cold** |
| 3 | What is the smallest first version? | human | no |
| 4 | What is the hard part, in **this** code? | `@serena-lookup` | **yes — cold** |
| 5 | What does it cost you if you never build it? | human | no |

**Question zero is asked first, before any lookup is dispatched**, so no lookup has returned
when the user answers it. Read the destination first — from the memory *what this project
is and who it is for*, or from the map's Notes — and quote it in the question. The user
judges the feature against what the project already recorded, not against a destination
invented on the spot to fit it. `/pitch`'s own question zero is untouched: that one is asked
once, at a project's birth. This one checks against what it wrote down.

> ❓ **Q0 of 6** — **Does a daily challenge move the game toward "a puzzle game people
> come back to every day, on the Play Store"?**

**"Just me" is a complete answer to question 1**, as on `/pitch`. Do not push for users the
product does not claim to have.

**On question 3, push on size — once, properly.** The first answer is almost always too big.
Ask what could be cut and still ship the feature's point. *"A daily level, a leaderboard,
streaks, and a push reminder"* cut to *"one seeded level a day, no leaderboard"* is the
push working. If after real pushback they still cannot name a first version, that is hard
kill 1 and it fires.

**Question 5 informs and never kills.** "Nothing much" is an honest answer and a fine one.

**A decision the user settles in the gate is settled.** *"Same level worldwide, or by local
date?"* — the user answers *"by local date; nobody waits for midnight UTC"*. That becomes a
constraint with a trace, not an open decision. What they cannot settle here stays open, and
open decisions are what the route turns on.

## Briefing the cold lookups

Three dispatches, each answering one question. **State each one's role in one line as you
dispatch it** — that line plus the named agent or skill is the whole persona.

**Before the inward lookups**, read the Serena verdict line in the repo's `CLAUDE.md`. On
*yes*, run `check-code`, then dispatch `@serena-lookup`. On *no*, Serena has no index to read:
dispatch `general-purpose` at `light` instead, read-only, under escape 1 of the `code-access`
skill (the code is not indexed by Serena), and have it name that escape in its report.

| Dispatch | At | Role, in one line |
|---|---|---|
| `@serena-lookup` | Q2 | an inward reader answering *does the product already do this?* |
| `/research` subagent | Q2 | an outward searcher answering *is there a library or a known pattern for this?* — tier `standard`, model and effort set explicitly from that row of the `dispatch-weight` ladder |
| `@serena-lookup` | Q4 | an inward reader answering *what in this code depends on, or would have to change for, this?* |

Give each a **question, not a topic** — *"is there a daily or date-seeded level anywhere,
and what generates levels?"*, not *"look at level generation"*.

> **Never tell a lookup how the user feels about the feature**, how much they want it, what
> verdict you are leaning towards, or what you hope it finds. Give it the question and
> nothing else.

**They run cold, and that is the point.** A fresh agent never heard the enthusiasm, so it
cannot mirror it.

**The interview carries on while they run, so you own checking on them.** Tell the user how
long you expect each to take as you dispatch it, and check at each multiple of that. A lookup
that never came back is not a verdict of "nothing found", and the Q2 lookup arms hard kill 2.
The outward search writes its findings to `research.md` in this run's handoff folder.

In the example, the Q2 lookup returns `LevelGen.seed()` at its `file:line` — levels are
already generated from a seed — and **no scheduler**: nothing in the game runs on a date.
The research subagent finds nothing worth a dependency. The Q4 lookup names who calls
`LevelGen.seed()` and that the save file has no notion of a day. The hard part is small:
a seed from the local date, and remembering that today's level was played.

## The hard kills

Apply these **mechanically**. They are not weighed, not scored, and never balanced against
how much the user wants the feature.

| # | Hard kill | Fires when |
|---|---|---|
| 1 | **No first version** | after real pushback on question 3, they still cannot name the smallest version of the feature |
| 2 | **The product already does it** | the Q2 lookup found it, **and it works**. Point at the code — the `file:line` sites the lookup returned |

**"Found something close" is not hard kill 2.** `LevelGen.seed()` is half the feature, not
the feature: it becomes a constraint on the build, never a kill. Kill 2 fires only when the
thing the user asked for is already there and working. When the lookup's sites leave doubt,
dispatch `general-purpose` at `standard`, read-only: it runs only the build, run and test
commands `CLAUDE.md` names, edits no file, and reports whether the thing works. A doubt that
survives that run is not a kill.

**When one fires, say so plainly and stop weighing.** Do not offer ways to rescue it, and do
not carry on to the next question hoping it balances out. Record it and go to the verdict.

**A hard kill that has fired cannot be un-fired**, by you or by the user.

**One reroute, not a kill: off-destination.** Question zero answered *no* means the feature
pulls the product somewhere it has not decided to go. That is not this gate's call to make
in either direction. Choosing a new destination is adoption's job, so stop, record it as
**rerouted**, and point at [`/adopt`](../adopt/SKILL.md). Do not ask questions 1–5 first.

## The verdict — a closed `:feature` issue

**Always, on every outcome — build, kill, or reroute.** Create one issue labelled
`<LABEL-PREFIX>:feature`, then *close* it at once. It is a record, not a ticket: nothing is
worked from it, and the route's own tickets carry the work.

**You do not post it. @poster does, from one batch you draft** (`orchestrator-mode`, Where work
goes) into `poster-batch.md` in this run's handoff folder, writing the file anew. Each item is
one write: its intent, its target and its exact text. Creators come first, so every `#{key}`
names an earlier item:

1. a `label` item creating each label the batch applies that the tracker does not have yet
   (check the tracker's labels once; GitHub refuses a label that does not exist) — on the
   first run of this gate, `<LABEL-PREFIX>:feature`. Its text is the adapter's label-create
   command, written out (GitHub: `gh label create "<LABEL-PREFIX>:feature"`). Where the
   adapter's `label` verb has no create step (Jira, GitLab), the batch carries no such item;
2. `create ticket`, with no parent, label `<LABEL-PREFIX>:feature`, `key: feature`: the record
   below. On a build, its route row reads `recorded by the last edit`;
3. **the close, its own item:** `close #{feature}`. The poster closes a ticket only on an
   explicit `close` item, and accepts the placeholder because `feature` names a create earlier
   in the same approved batch. No pull request will close this record, so nothing else does;
4. on a build, the route's items (*The route*, below), each quoting `From feature #{feature}`
   in its trace line;
5. on a build, last: `edit body #{feature}` — the whole record again, its route row naming the
   new tickets by their placeholders, such as `#{t1}`.

A kill or a reroute stops at item 3. **The batch always holds a `close` item, so on every
tracker:** show it, every item exactly as it will post, and ask. On a yes, add the line
`approved: yes — <who/when>`, then dispatch @poster at `light` with the file's path and its
folder.

**On a local-markdown tracker** there are no `label` items (the `Type:` line is the label),
each item names its file path, a `create ticket` path carries its number, one past the highest
there has ever been in that folder, and its text is the whole ticket file. The record and a
one-ticket route go in `issues/` beside the product's `map.md`; a small map is a new
`tickets/<feature-slug>/` folder.

- **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show the
  user the reason and the items under the last `## Unposted` of `poster.md`, to post by hand in
  file order. A `#{<name>}` still there takes the id `poster.md` lists for it, or that of the
  ticket they have just made for it, and they give you the new ids. **Once they say they pasted
  it, read the tracker back yourself** — a gate read, inline — for each item's text or state.
  All there → go on as after `done`. Otherwise say what is missing, make no further write, and
  end with the `next-steps` block naming it.
- **If a batch fails part-way**, read `poster.md` in the batch's folder. Re-draft only the
  items under its last `## Unposted`, with the real ids in place of any placeholder whose
  creator posted. That is a new payload, shown again and asked again. Never send the same
  batch twice, and never change an item's text to get it through.
- **`partial` with nothing under `## Unposted`** means the stored text or state differs from
  what was sent. Where the only difference is that item 2 now shows item 5's body, that is the
  edit you asked for: check item 5's text against the tracker yourself and go on. Otherwise
  show the user its `stopped at:` line, make no further write, and end with the `next-steps`
  block naming it.

| It holds | What you write |
|---|---|
| **Title** | the feature, short — *Daily challenge* |
| **The verdict** | **build**, **kill**, or **rerouted** — and on a kill, **which rule** killed it, at the length past-you will need in a year |
| **The gate answers** | the settled answer to each question asked, 0 to 5 |
| **The lookups** | each report verbatim, its `file:line` sites intact |
| **Settled in the gate** | each decision the user settled — *by local date, not worldwide* |
| **Still open** | each decision the user could not settle — *do we need a server for a leaderboard?* |
| **The route** | on build: the map or ticket it went to, by id |

**Not the ideas file.** That file holds projects. A feature belongs to a product, so its
verdict lives in that product's tracker, where the next run of this gate searches for it.

When no hard kill fired and the destination held, **the user decides build or kill**, with
question 5's answer in front of them. Recorded either way.

## The route — fog decides, never size

On **build**, the route turns on one thing: are there open decisions? Size never chooses
it. A large feature with nothing left to decide is still one work ticket — and if it is too
big for one sequential pass, that is
[the decompose path](../../../docs/shared/09-decompose-path.md), which `/start-ticket`
already takes. A small feature with one real unknown still goes through charting.

Check the rows in order. Stop at the first that applies.

| | When | Route |
|---|---|---|
| 1 | **An open map exists** | Add to **that** map: each open decision as a child ticket, typed as charting types them — or, with none open, one child ticket for the feature itself. **One product, one open frontier.** Next: `/charting` against that map. |
| 2 | **No open decisions** | **One work ticket**, in cut-backlog's shape, below. Next: `/start-ticket` against it. |
| 3 | **Open decisions** | **A small map**: one issue labelled `<LABEL-PREFIX>:map`, taking the next free issue number, its Notes holding the feature's smallest version and `From feature #23 — daily challenge`. Each open decision becomes its child ticket, typed as charting types them. Next: `/charting` against it. |

**Each row's items**, in the batch:

| Row | Items |
|---|---|
| 1 | one `create ticket` per open decision, or one for the feature: parent the open map's literal id, label `<LABEL-PREFIX>:<type>`, keys `t1`, `t2`, … |
| 2 | one `create ticket`, with no parent, `key: t1`: the ticket below |
| 3 | `create map`, label `<LABEL-PREFIX>:map`, `key: map`; then one `create ticket` per open decision, parent `#{map}`, label `<LABEL-PREFIX>:<type>`, keys `t1`, `t2`, … |

On rows 1 and 3 each ticket's body is its question, then `From feature #{feature} — <name>`,
and where one of the new tickets waits on another, add a `mark blocked` item after both
creates. Row 3's map body holds **Destination** (the feature's smallest version, working),
**Notes** (the product's recorded destination, the smallest version, `From feature #{feature} —
<name>`), an empty **Decisions so far**, **Not yet specified** and **Out of scope** (what was
cut). In a draft, every `#23` below is `#{feature}`.

**Row 2's ticket has the five parts
[`/cut-backlog`](../cut-backlog/SKILL.md) gives every unit**, so `@ticket-analyzer` reads it
the same way. The constraints are **copied in**, each traced to the gate. With the
leaderboard cut from the first version, the daily challenge has nothing open, and verdict
issue `#23` routes to:

**Title:** `Play today's daily challenge`

```markdown
Open the daily challenge and play the same level as everyone else on your local date.

## Constraints

- Seed the level from the local date through `LevelGen.seed()`. No new generator.
- Local date, not UTC. No server, no network calls.
- One play per day counts; the save file records the date last played.

---
Where this came from
- From feature #23 — daily challenge
- Seed through LevelGen.seed() — gate answer, #23
- Local date, not UTC — gate answer, #23
- One play per day — gate answer, #23
```

There is no `needs #… first` line here because nothing blocks it. Where the feature does
wait on an open ticket, the line goes after the first one, as in cut-backlog.

**Keep the leaderboard and the route changes.** *"Do we need a server for a leaderboard?"*
cannot be settled in the gate — it is fog. That is row 3: a small map, with that question
as its first ticket, typed `research`.

## Order of operations

```
   search closed :feature issues   ── killed / rerouted / built? say so first
        │
   seam check, read-only
        ├── fails, no open map   ──► STOP: name the checks, point at /adopt
        ├── fails, open map      ──► STOP: finish charting first
        │
   Q0 ──► human, against the RECORDED destination  ── before any lookup
        ├── no ──► REROUTE to /adopt
        │
   Q1 ──► human
   Q2 ──► COLD @serena-lookup inward  +  COLD /research outward
   Q3 ──► human, you push on size                  ── hard kill 1
   Q4 ──► COLD @serena-lookup — the hard part, in this code
   Q5 ──► human, informs only
        │                                          ── hard kill 2 when Q2's report lands
   verdict ──► BUILD │ KILL
        │
   create the :feature issue, close it   ── always
        │
   on BUILD, route by fog:
        open map?        ──► onto that map         ──► /charting
        nothing open?    ──► one work ticket       ──► /start-ticket
        decisions open?  ──► a small map           ──► /charting
```

## Ending

**Every outcome ends with the `next-steps` block**, after the report. What it carries
differs by outcome:

| Outcome | Landed | Next command | Session |
|---|---|---|---|
| **Stopped at the seam, no map** | the failing checks, by number; nothing created | `/adopt` | fresh: adoption surveys the whole project |
| **Stopped at the seam, open map** | the failing checks and the open map, by id | `/charting` with that map's number | fresh: charting is sized to one |
| **Rerouted** | the closed `:feature` issue, by id | `/adopt` | fresh: adoption surveys the whole project |
| **Killed** | the closed `:feature` issue, by id, with which rule killed it | none — a kill is a recorded no, not a deletion | this one is over |
| **Build, onto the open map** | the `:feature` issue and each new child ticket, by id | `/charting` with that map's number | fresh: charting is sized to one |
| **Build, one work ticket** | the `:feature` issue and the ticket, by id | `/start-ticket` with that ticket's id | fresh: one ticket per session |
| **Build, a small map** | the `:feature` issue, the new map and its tickets, by id | `/charting` with the new map's number | fresh: charting is sized to one |

Nothing to commit on any of them: this gate writes to the tracker, through `@poster`, never to
the repo. The one exception is a local-markdown tracker, whose ticket files are uncommitted
edits in the repo: name them under *Yours now*. Anything the batch did not post goes there
too, and where the ticket or map the next command needs is one of them, there is no next
command until it exists. Fill every argument in — `/start-ticket 24`, never a
placeholder.

## Stop condition

The gate is done when the `:feature` issue is closed with its verdict, and on *build*, when
the route's tickets exist. It also ends, with nothing created, on a stop at the seam, and with
the missing items named where a batch did not post in full. Each ending gets the `next-steps`
block.

**It is not done when you have run out of questions**, and it never starts the build.
Implementing the feature in this session is the one thing it must not do: the next unit is
sized to a fresh context.
