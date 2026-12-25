---
name: charting
description: >-
  Chart an effort that is too big for one session and whose route is not yet visible —
  turn the fog into a map of tickets on the issue tracker, then resolve them one per
  session until nothing is left to decide. Use when the goal is clear but the way to it is
  not, when work will span many sessions, or when the user says "chart this" / "map this
  out" / "I don't know where to start". NOT for work you can already plan in one pass.
---

# Charting — find the way, don't charge at the destination

An idea arrives too big for one session and wrapped in fog: you can see the
**destination**, but not the route. Charting is the work of finding that route. It writes
the route down as a **map** on the issue tracker and then walks it, one ticket per
session, until nothing is left to decide.

> Prior art: the `wayfinder` skill. This is a re-derivation, not a copy.

**The stage is charting. The artifact is the map. They never share a name.**

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the destination and grilling interviews, the research-list nod, the map and ticket reads, the label check, the frontier and whole-graph fetches, memory reads, the `.gitignore` check, a findings file already in `research/`, the resolution comment, the poster-batch and memory-entry drafts and gates, the read-back of a hand-posted batch, the check for a batch that stopped part-way, the `State:` stamp on a local `map.md`, the picture file, the checkpoint line.
Dispatched in this flow: code questions → @serena-lookup, research → the research agents the `research` skill describes, a `prototype`'s build → general-purpose, tracker writes → @poster, memory writes → @memory-writer, the session's own git changes → @git-operator (pipeline agents keep the git their charters give them), a missing `.gitignore` line or the settled names' copy → general-purpose (a light writer), the review of that copy → general-purpose (read-only). A `make` ticket is not dispatched from here: it is handed to its build command. Anything not listed inline is a dispatch.
A command that loads this skill keeps its own step 0; this one adds nothing to it.

## The destination is an input

Charting does not know what you are building. **Whoever invokes it supplies the
destination**, every time — a spec to hand off, a decision to lock before planning
starts, a change made in place. The map is domain-agnostic. It charts a docs effort as
readily as a migration.

If no destination was supplied, that is the first thing to settle, and it is settled with
the human before a single ticket exists. The destination fixes the scope, so everything
downstream depends on it.

## Decide or make — one or the other, never both

> Every ticket is a **decision** or a **make**. A decision ticket writes no files. A make
> ticket decides nothing new. If it finds a real decision, it **stops and opens one**.

They cannot share a ticket because they end differently. A decision ends when the human and
the agent agree, which nobody can predict. A make ends when the file is on disk. Put both
in one ticket and the unpredictable half eats the context the predictable half needed.

A decision ticket normally spawns its make ticket on close. That is the system working, not
a ticket that ran long.

**Charting charts; it does not execute.** The pull to go and do the work *while inside a
decision ticket* means you have reached the edge of the map. Open a make ticket and hand
off.

## Talk to the tracker in verbs, never in commands

Charting never names a tracker and never writes a raw CLI call. It states an intent in the
contract's vocabulary, and the one installed adapter doc at `~/.claude/tracker.md`
answers it. One tracker in context, never four.

| | Verbs |
|---|---|
| **Small** | create · read · list · comment · close · reopen · edit body · link child to parent · label · claim · mark blocked · *is this blocked?* · retitle · delete a ticket *(never through the poster)* |
| **Composed** | *the frontier* — the open, unblocked, unclaimed children of a map<br>*the whole graph* — every child with its state, claim, blockers, body and comments |

**Blocking is a question, not an edge.** Ask *"can I start this ticket right now?"* and let
the adapter go and check. A `Blocked by:` line is a claim about the past — it still says
*blocked* after the blocker resolves.

**Retitling is normal while mapping.** Ask for the `retitle` verb rather than improvising it,
and never reuse a deleted ticket's number.

**`claim` names whoever holds the ticket now, not only this session.** A ticket handed to a
person outside the session is claimed *to them*. That is what keeps it off the frontier while
it is in someone else's hands. A `research` ticket is never claimed (*Chart the map*, step 5).

### Every write goes through the poster

**You do not write to the tracker. @poster does, from a batch you drafted.** Every verb above
that changes something — create, comment, close, reopen, edit body, link, label, claim, mark
blocked, retitle — is one item in a batch. The steps below name one batch per step.

- **Draft the batch** into `<workspace>/.claude/handoffs/<flow-slug>/poster-batch-<step>.md`
  — `<flow-slug>` is the folder the calling flow already uses for this map, else the map's
  slug. One item per write: its intent, its target id, its exact text. Draft these writes as
  one poster batch (`orchestrator-mode`, Where work goes) and dispatch @poster. Write the file
  anew each time, so no older `approved:` line carries over.
- **Where the adapter keeps the tickets as files, each item names its file path.** A new map is
  `map.md`. A `create ticket` item's path carries its number, one past the highest there has
  ever been, and its text is the whole ticket file.
- **An item that needs an id another item creates** — a ticket under the map, `Blocked by:
  #<new>` — gives the creator a `key: <name>` and writes `#{<name>}` where the id goes, in the
  later item's text or target. The creator comes first in the file. The poster fills every
  placeholder in the one run, in the adapter's ticket reference form (`see #{design}` posts as
  `see #42` on GitHub).
- **A batch that creates a map or ticket starts with `label` items**, one creating each label it
  applies that the tracker does not have yet (check once; GitHub refuses a label that does not
  exist). Each targets the repo, and its text is the adapter's label-create command, written out
  (GitHub: `gh label create "<name>" --repo <owner>/<repo>`). Where the adapter's `label` verb
  has no create step (Jira, GitLab, local files), the batch carries no such item.
- **Close only by an explicit item.** A close is its own item, `close #<id>`, naming the ticket
  by its literal id, and it sits in the batch you show and the user approves. No resolution
  comment, state edit or body rewrite closes a ticket, and the poster refuses one that tries.
  Every chart ticket, a make included, closes this way: no pull request closes one.
- **Never delete.** The poster refuses a delete every time. To clear a ticket off the map,
  close it with a comment that says why, or rewrite its body. If a delete is truly wanted,
  say so and the user does it by hand.
- **On a shared tracker, and for any batch with a `close` item, show the batch first** — every
  item, exactly as it will post — and ask. On a yes, add the line `approved: yes — <who/when>`
  to the file.
- **Then dispatch @poster** at `light`, with the batch file's path and its folder.
- **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show the
  user the reason and the items under the last `## Unposted` of `poster.md`, to post by hand in
  file order. A `#{<name>}` still there takes the id `poster.md` lists for it, or that of the
  ticket they have just made for it, and they give you the new ids. **Once they say they pasted
  it, read the tracker back yourself** — a gate read, inline — for each item's text or state.
  All there → go on as after `done`. Otherwise say what is missing, make no further write, and
  stop once no research agent is still running. **Before drafting a comment for a ticket, read
  its comments** and leave out what is already there: an earlier hand-post can stop half-way.
- **If a batch fails part-way**, read `poster.md` in the batch's folder. Re-draft only the
  items under its last `## Unposted`, with the real ids in place of any placeholder whose
  creator posted. That is a new payload, shown again and asked again where the rule above
  asks. Never send the same batch twice, and never change an item's text to get it through.
- **`partial` with nothing under `## Unposted`** means the stored text or state differs from
  what was sent. Show the user its `stopped at:` line, make no further write, and stop once no
  research agent is still running.

## The map

One issue labelled `<LABEL-PREFIX>:map`. Its tickets are its child issues. The map is an
**index, not a store**. A decision lives in exactly one place, its own ticket, and the map
only gists it and links to it.

**The map issue is found by its label, never by its number.** A pitch-born repo's map is #1;
an adopted repo's takes the next free number. While a map is open,
[`/add-feature`](../add-feature/SKILL.md) may add child tickets to it — **one product, one
open frontier** — and charting walks them like any other.

```markdown
## Destination

<what reaching the end of this map looks like. One or two lines; every session
orients to it before choosing a ticket.>

## Notes

<domain; skills every session should consult; standing preferences for this effort>

## Decisions so far

<!-- GENERATED — rebuilt from the closed children. Never hand-append. -->

- [<closed ticket title>](link) — <its resolution comment's leading gist>

## Not yet specified

<!-- in-scope fog you cannot ticket yet; graduates as the frontier advances -->

## Out of scope

<!-- work ruled beyond the destination; closed, never graduates -->
```

Open tickets are **not** listed. They are open child issues, found by asking for the
frontier.

### Two sections are authored, one is generated

| Section | Treatment |
|---|---|
| Destination | authored once |
| Notes | authored once |
| **Decisions so far** | **generated — rebuilt from the closed children, never hand-appended** |
| Not yet specified / Out of scope | authored, edited constantly, derived from nothing |

Regeneration is the rule because no tracker has optimistic concurrency on a body edit: two
sessions appending an hour apart silently lose one of the writes.

**Rebuild it by asking for *the whole graph*, not by reading twenty tickets one at a time** —
every closed child's leading gist, in one verb.

**The authored sections get a rule instead of a lock:** *re-read the map body immediately
before drafting the rewrite. Never draft from the copy you loaded at session start.*

### The picture

**Only if the page template is installed at `~/.claude/dependency-graph.html`.** When the
human asks for the picture: ask for the whole graph, fill that page's data slot, write the
result to `.claude/dependency-graph.html` in the repo being worked on, ensure `.claude/*`
(not `.claude/`, under which the exceptions do nothing) is in that repo's `.gitignore`
**with `!.claude/agents/` and `!.claude/skills/` beside it**,
and open it. The page's own header comment carries the schema and the two rules that fail
silently. It is for the human, not for you.

**Writing the picture file is yours, inline** — it is your own state under `.claude/`. **The
`.gitignore` is a repo file, so you do not edit it.** Check it inline. All three must hold:
`git check-ignore -q .claude/dependency-graph.html` succeeds;
`git check-ignore -q .claude/agents/x.md` **fails**, because agents must not be ignored; and
`.gitignore` holds the line `.claude/*`. If any does not, dispatch general-purpose at `light`
as a no-specialist writer, with `tdd: not applicable — config`. Its brief: write only
`.gitignore`; leave it holding `.claude/*`, then `!.claude/agents/`, then `!.claude/skills/`;
replace any `.claude/` line; run no git. This skill commits nothing. Where the calling flow
commits that file, it goes through @git-operator, whose dispatch carries the repo path, the
expected starting branch, the exact command list (`add .gitignore`, `commit -F <file>`), the
message file and the handoff folder for `git-operator.md`.

**Set `startCommand` to the command that starts one ticket in the flow walking this map**,
so a clicked ticket shows it. `/charting {n}` when this skill is walked directly. A wrapping
command that walks the map itself — `/resume-massive` — names its own, and its wins. Where
ticket ids carry a key prefix, put the prefix in the template (`/charting ABC-{n}`). Where the
adapter numbers tickets per effort, name the effort too (`/charting <effort-slug> {n}`) once
more than one is open.

**On the solo path, set `"held": true` on Name the stack while any ticket outside the tail is
open**, at every write and regeneration. Never add a blocker edge to show the tail rule.

**Regenerate it on every ticket close**, as the last step of the close (step 7 below), and
at the end of charting the map (its step 6). Write the file; do not open it. The next
session then opens a picture that already shows the new frontier, instead of one a close
behind. **If the template is not installed, a close skips this silently** — the text
fallback below is for when the human asks.

**One repo is the default, not the only case.** An effort with no single owning repo has no
`.gitignore` to edit and nowhere obvious to write — so where the adapter says the map lives,
the picture lives beside it, and the two gitignore rules do not apply. That is the only
override; absent it, use the paths above.

**If the template is not installed and the human asks for the picture, say so once, then ask for *the whole graph* and print
the same facts as text**: the destination in one line, the frontier by number and name, what
is blocked and on what, and the closed count. **Print it; never write it to a file.** That
would be a second store, stale from the moment it lands.

## The leading-gist rule

> **Every resolution comment opens with a one-line gist.** The rest may run as long as it
> needs to.

This is **contract, not style**: it is what makes "rebuild from the closed children" a
concatenation of first lines rather than twenty re-summarisations, which would be expensive
*and* give a different answer every run.

The gist must be recoverable **from the ticket**, not only from the map.

## Refer to everything by name

Maps and tickets are issues, so each has a title. In everything the human reads — your
narration, the map's decision list — use that title. A wall of `#42, #43, #44` is
illegible; names read at a glance.

**The link target is the id; the link text is the title.** Identity is the id and the title
is decoration, which is why retitling never breaks anything.

## Tickets

A child issue of the map, sized to one agent session:

```markdown
## Question

<the decision or investigation this ticket resolves>
```

The answer is **not** in the body. It is posted as a resolution comment on close. Assets
made along the way are linked, never pasted in.

Each ticket carries one `<LABEL-PREFIX>:<type>` label. **A type is a session shape**, and
for the `make:*` types it is also the dispatch:

| Type | Who drives | Backed by | Use when |
|---|---|---|---|
| `research` | agent alone (AFK) | `/research` | the fact lives outside this workspace — vendor docs, a spec, an RFC |
| `grilling` | human in the loop | `/grilling` | the default for a decision. A judgement only the human can make — see the exception below, which is solo-only and does not change what the type *means* |
| `prototype` | human in the loop | `/prototype` | "how should it look / behave" — make something cheap and rough to react to |
| `task` | either | needs none, by design | manual work blocking a decision: an account to open, access to provision, data to move |
| `make:<layer>` | agent | `@<layer>-specialist` | a piece of the destination, built in one layer of your implementation chain |

**`make:<layer>` is one row, not a list, and you do not enumerate it here.** The layers are
whatever your repo's `CLAUDE.md` declares as its implementation chain — the same source
`/adapt-to-stack` generates the specialists from. A chain of `schema → service → consumer`
gives you `make:schema`, `make:service`, `make:consumer`, dispatching to
`@schema-specialist` and its siblings.

**No declared chain means no `make:<layer>`, and that row is simply off the table.** A map
charted before its repo is scaffolded has no `CLAUDE.md` to read a chain from and no
specialists to dispatch to. `/adapt-to-stack` has not run yet. Do not invent layer names
to fill the gap. A make ticket on such a map carries no layer (its type is plain `make`), has
no specialist, and should be rare enough to be worth a sentence in the map's Notes explaining why it is there.

**The `make:<layer>` label names the specialist.** Charting dispatches none itself: it hands
the make to its build command (*Work through the map*, step 3). Cross-layer ordering is
expressed as blocking edges between tickets, never as a hardcoded chain: on a given map the
chain order often is not the order the tickets have to run in.

**HITL types never resolve without the human.** An agent that answers its own grilling
question has broken the ticket, not finished it. The break is not that an agent *answered*,
but that a decision got made with **nobody owning it and nothing recording on what basis**.

> **One driver is excepted** — [I'm feeling
> lucky](../../../docs/solo/08-feeling-lucky.md), and only while it is driving. That doc owns
> the exception and states what buys it. If it is not driving, this rule is flat.

`task` and the makes both *do* rather than decide, and they are not the same thing. A make
delivers a piece of the destination. A `task` delivers something outside the codebase — an
account, an access grant, a file moved — whose only purpose is to unblock a decision.

### One name per thing

Write a name down when it is **contested, or when a newcomer would read it wrong**. Two
words for one thing costs a mapping to explain in every later session, and a word read the
wrong way costs more, because nobody notices.

A settled name then lives in **two homes, in sequence**:

| When | Home | Written by |
|---|---|---|
| Charting | the map's **Notes** | the session that settles it, **inline** (drafted then, posted by @poster in that step's batch) |
| Once the repo has a `CLAUDE.md` | the repo's **`CLAUDE.md`** | greenfield, the bootstrap step that writes that file; on an existing repo the file is already there, so closing the map dispatches a writer (*When the map closes*) |

**Write inline, prune at the tail.** Only the session that settled a name knows why *that*
word won, so it goes into Notes while that session still holds it. The last pass before the
hand-off is **subtractive only**. Delete the names that died, never invent one.

**No number.** A name earns its line only if it stops a wrong turn, which is the ruler
`CLAUDE.md` is already priced by.

**Never memory.** `CLAUDE.md` is loaded and memory is searched. And you cannot search for a
name you do not know you have the wrong way round.

**One collision is already live in your own session.** Step 2 runs
[`grilling`](../grilling/SKILL.md), whose *askable now* is questions in a conversation, while
the **frontier** here is tickets on a map with no open blockers. Both are loaded at once, so
say which you mean.

### The tail — solo path only

**You are on the solo path when the destination you were handed is** *a backlog of work units
on a scaffolded repo that passes the seam*. Every other destination — a team map, a docs
effort, a migration — has no tail, and nothing in this section applies to it.

On the solo path the map ends in two tickets, **the tail**:

| | Ticket | Type |
|---|---|---|
| 1 | **Name the stack** | `grilling` — what the stack is, the layer chain, the test gate and the Serena verdict. Its resolution also names the toolchain the owner must install |
| 2 | **Write the bootstrap checks** — the exact build command, the test command if the stack gates on one, the Serena index check if the verdict calls for one | a make with no layer, per the no-chain rule above |

**Neither is takeable while any other ticket on the map is open** — except the owner tasks
closing Name the stack opens, which never hold Write the bootstrap checks: writing the
commands does not need the toolchain installed. That is a rule you apply,
not edges you wire: blocking the tail on every ticket would need a new edge for each ticket
you create. The one edge is ticket 2 blocked by ticket 1. The adapter's frontier does not
know the rule, so you apply it yourself when choosing (step 2 below), and the picture shows
it as *held*.

**The early-stack escape.** When a product question truly cannot be answered without the
stack — *"should this work offline?"* — take Name the stack early. Comment the stack and why
it was taken early, and keep the ticket open: the layer chain, the test gate and the Serena
verdict stay open on it, and it closes at the tail like any other tail ticket.

How the stack is chosen is
[`docs/solo/06-choosing-the-stack.md`](../../../docs/solo/06-choosing-the-stack.md).

## Fog of war

The map is *deliberately* incomplete. Do not chart what you cannot yet see.

**The test is whether you can state the question precisely now, not whether you can
answer it now.**

- **Ticket it** when the question is already sharp, even if it is blocked and you cannot
  act on it yet.
- **Leave it in Not yet specified** when you cannot yet phrase it that sharply. Do not
  pre-slice fog into ticket-sized pieces; one patch may graduate into several tickets, or
  none.

Resolving a ticket clears the fog ahead of it. Graduate whatever is now specifiable into
fresh tickets, and **delete each graduated patch from Not yet specified** so it lives in
exactly one place.

## Out of scope

Fog only ever gathers *toward* the destination. Work beyond the destination is not fog.
It is out of scope, and it gets its own section. Scope, not sharpness, lands it there.

Out-of-scope work never graduates. It returns only if the destination is redrawn, and then
as a fresh effort, not a resumption.

When a ticket that already exists turns out to sit past the destination, **close it** — a
closed ticket is unambiguously off the frontier — through an explicit `close #<id>` item in
the approved batch, and leave one line under **Out of scope**
with the gist, the reason, and a link. It stays *out* of Decisions so far, which records
the route actually walked. A scope boundary is not a step on it.

## Reading code — Serena, and the greenfield exception

**Code questions go to @serena-lookup, after the `check-code` short check** — never whole-file
reads or a grep sweep.

**And if nothing is indexed yet, the lookup says so: stop asking, and say which situation you
are in. Never fall back to globbing the tree.** Charting is general, so it meets both worlds: on a day-one repo an empty index is
**correct**, not broken; on an existing codebase a sparse index is a real finding. Either way
the answer is stop, but say which situation you are in.

## The two modes

```
   CHART ONCE                      THEN, ONE TICKET PER SESSION
   ──────────                      ────────────────────────────
   destination                     load the map (low-res)
        │                                │
   grill breadth-first             claim a frontier ticket ── read it back
        │                                │
   create the map                   resolve it ─── decide ──► no files
        │                                │      └── make ────► its build command
   create tickets ─► wire blockers       │
        │            (same batch)   gist + close + regenerate the map
   fire research subagents               │
        │  and record each         graduate the fog ──► new tickets
   write the picture                     │
        │                          regenerate the picture
       STOP                              │
                                    ◄────┘  until the frontier is empty
                                         │
                                    map closes ──► bank the conclusion
```

**On every entry, before either mode, look for a batch that stopped part-way.** Where a
`poster.md` under `<workspace>/.claude/handoffs/` lists items for this effort's map or its
tickets under its last `## Unposted`, check the tracker for each. For those it still does not
hold, offer to post them: on a yes, draft just those, as for a batch that failed part-way
(*Every write goes through the poster*), then read the tracker again. On a no, name them and
carry on. Where the map itself did post, never chart a second one.

### Chart the map

1. **Name the destination** with the human. It fixes the scope, so it is settled first.
2. **Grill breadth-first** — fan out across the whole space rather than deep on one
   thread, surfacing the open decisions and the first steps takeable now. **If no fog
   surfaces**, the way is already clear and the effort fits one session: say so and stop.
   You do not need a map.
3. **Create the map** — Destination and Notes filled in, Decisions so far empty, the fog
   sketched into Not yet specified. It is the first item after any `label` items in the step
   3-4 poster batch, with `key: map`. Its title names the map's key — the tracker id of the ticket the effort hangs
   off, where there is one, else the map's slug — which is how a later lookup by key
   (`/start-massive`, `/resume-massive`) finds a hosted map.
4. **Create the tickets you can specify now**, then wire the blocking edges — all in that one
   poster batch. Issues need ids before they can reference each other, so each ticket is an
   item with its own `key:` and its target set to `#{map}`, and each edge is a later item that
   names the two tickets it joins by `#{<key>}`, so the poster fills the ids in, in the one
   run. On the solo path, create the tail too, and wire Write the bootstrap checks blocked by
   Name the stack in the same batch.
5. **Fire the research subagents** for every `research` ticket, in parallel, but **name
   the list, each with its tier, and get the human's nod first**, since each one spends a
   background context. No yes → no agent, and the tickets stay on the frontier.
   - **A `research` ticket is never claimed**, on any tracker: a hosted tracker takes only
     real users as assignees. It stays open until its result is recorded, so a second session
     could start the same one. That is accepted; add no other lock.
   - **Each dispatch states a persona**: the role in one line — a cold searcher answering this
     one ticket's question — plus the skill that supplies its discipline, `research`. That
     pair is the persona, and it is why no agent template exists for this dispatch to prefer.
   - **Findings go to `research/<NN>-<slug>.md` in the map's folder** — beside `map.md` where
     the map is a file, else `<workspace>/.claude/charts/<flow-slug>/`. **The agent posts
     nothing to the tracker:** its prompt says so, and asks for a one-line gist and that path
     back.
   - **Then check on them at each multiple of the expectation you stated** — you are told when
     one finishes and never while it is silent, so an agent that died and one still working
     look the same until you look.
   - **Record each report** as it arrives, as *Work through the map* step 4 records any
     ticket: one approved batch holding the resolution comment (the gist on line one, then the
     findings path, never the findings pasted in), the `close #<id>` item and the Decisions so
     far rebuild. Then its step 5, where the result sharpens fog or invalidates a ticket. An
     agent that returned no findings file, or overran, gets no batch: its ticket stays open.
     A batch the user turns down posts nothing: the findings file stays, and a later session
     records from it.
6. **Write the picture**, if the page template is installed — after the research records,
   so the tickets they closed draw as closed. Do not open it unless asked.
7. **Stop — once every research agent's report has been dealt with, or the agent has been
   reported as overrun.** Keep the turn until then. An overrun is never re-dispatched without
   asking. A session that stops early can take its background agents with it. Apart from
   recording research, this pass resolves no ticket. Sizing the map is one session's work.
   **Then the `next-steps` block**: the map and its tickets by name; what is the user's now,
   such as research still open; `/charting` with the first takeable ticket's number filled in;
   and a fresh session, because one ticket is sized to one context.

### Work through the map

1. **Load the map** — the low-resolution view, not every ticket body.
2. **Choose the ticket, then claim it.** **The operator** is the user running this flow: their
   tracker login, or on a local map their `git config user.name`. A claim in that name was
   left on by an earlier session, and the ticket is **resumable**. **Takeable** means open,
   unblocked, and unclaimed or claimed to the operator. *The whole graph* shows the claims.
   - The user named a ticket → take it. Not takeable → say why and stop.
   - Otherwise, in this order: a takeable ticket the operator already holds, other than a
     `task`; then the first on the frontier — on the solo path, skipping the tail while the
     tail rule above holds it; then a `task` the operator holds.
   - Nothing takeable → *Stop condition*.
   - **A claim naming anyone else is a handoff. Never take it over:** say who, and how long it
     has sat, and stop. One case is not a take-over: a `task` the user reports its holder has
     done → record it (step 4).

   **Claim it before any work**, as a one-item poster batch sent first. A `research` ticket is
   never claimed, and a ticket the operator already holds needs no new claim. **The poster
   reads the claim back: go on only on `done`**, because a claim that silently failed looks
   identical to one that worked. On anything else, say what it returned and stop; a `blocked`
   goes through the hand-post under *Every write goes through the poster* first.
3. **Resolve it.** Zoom as needed: **read** a related or closed ticket on demand — body
   *and* comments, because on a closed one the decision is in the comment; invoke the
   skills the Notes name. Then go by type:
   - `grilling` → you run it here, with the `grilling` skill. The human decides.
   - `research` → where `research/<NN>-<slug>.md` is already in the map's folder, send no
     agent: record from that file. A user who turns that batch down can have the research
     sent again. Otherwise send one agent, and record its report, as *Chart the map* step 5.
   - `prototype` → one `general-purpose` agent at tier `standard` builds a rough throwaway
     version, with the `prototype` skill's discipline in its prompt and its role stated in one
     line: a builder of something to react to, not to keep. It is never committed. The user
     reacts to it here and decides, and that reaction is its review.
   - `task` → the human does it. One the operator already holds: ask whether it is done. Done
     → record what they report and what it unblocks. Still outstanding when the session ends
     → steps 6 and 7, then end as under *When a session ends mid-ticket*.
   - a make → **it is not built here.** A wrapping command that walks the map itself
     dispatches by its own table, and its table wins. Walked by this skill:
     - a make that writes no file, such as the tail's *Write the bootstrap checks* → write the
       resolution with the user and record it;
     - a `make:<layer>` on a map `/start-massive` charted → `/build-chart-ticket <KEY>#<NN>`,
       then `/resume-massive <KEY>#<NN>`, which records it;
     - a make with no layer that writes a file, on a repo with no commit yet → it waits for
       the bootstrap and is not handed over. Close it as *Out of scope* describes, the comment
       and that line saying to build it after the bootstrap, so the map can still finish;
     - any other make → `/start-ticket <id>`. Its MR/PR takes `Ref:`, never a closing line
       (`commit-conventions`). Once it is built, `/charting` on this ticket records it.

     Handing a make over ends the session: the claim stays on, regenerate the picture (step
     7), and the `next-steps` block names the command, in a fresh session. **A make the
     operator already holds** was handed over or left part-way. For a `make:<layer>` on a
     `/start-massive` map, print `/resume-massive <KEY>#<NN>`, which records or builds it.
     Otherwise ask whether it is built, reviewed `APPROVE` and committed: yes → record it, the
     comment naming what was built, its branch and commit; no → print its command again and
     stop. The user may name another ticket instead.
4. **Record it** — one poster batch: the resolution comment (leading gist first), the
   `close #<id>` item, and the rewrite of Decisions so far (drafted from the whole graph plus
   this ticket's gist, after re-reading the map body). It holds a `close`, so it is shown and
   approved first.
5. **Update the map's edges** — one poster batch: graduate newly-specifiable fog into
   tickets (and rewrite the map body to delete each graduated patch), rule anything past the destination out of scope (a `close #<id>` item each), and
   close or rewrite tickets the decision invalidated (a close needs its item and a comment
   saying why; the poster never deletes). **A resolution that hands an action to a person
   outside the session** — an install, a sign-in, a device to get — **becomes a `task` under
   the map**, claimed to them in step 6. Closing Name the stack always does this, for the
   toolchain it named.
6. **If the ticket ends the session in someone else's hands, claim it to them** — one poster
   batch: the person who owes the access grant. Comment what was asked and when. This is not
   politeness; see below.
7. **Regenerate the picture**, if the page template is installed. Last, because steps 4–6
   all change what it draws — a close, new tickets, a handoff claim. Drawn before the claim,
   a handed-off ticket shows as frontier, which is the trap below. Write the file and do not
   open it.

**A handed-off ticket that stays unclaimed makes the map unfinishable.** A `task` waiting on
a person is open, unclaimed, and has no blocking edge, so it sits on the frontier, and every
later session picks it up and asks for the same thing again. The frontier never empties, so
the map can neither stall nor close. A `research` ticket is the exception: it is never
claimed, so it stays takeable until its result is recorded, from its findings file or from a
new agent.

**One ticket per session — research is the only exception**, because research runs AFK in
subagent contexts and does not spend the session's own.

**Then the `next-steps` block.** The ticket you closed and the one line it settled, what is
the user's now, the next takeable ticket by number and name, `/charting` with that number
filled in — the same command the picture shows for it — and a fresh session, because one
ticket is sized to one context. That is the rule above, said to the person standing in front
of it. A make handed over names its build command instead (step 3).

Expect other sessions to be editing the tracker concurrently. The claim is **advisory, a
note to others, not a lock**. No tracker can give you one. A stale claim is a nuisance
cleared by hand, not a jam.

## When a session ends mid-ticket

**Post a progress comment, and keep the claim.** Take this ending also when `context-checkpoint`
says `recommend-handoff`. The comment is a one-item poster batch; it carries no claim item, so
the claim stays. The tracker is the only durable surface
left — handoff files are scratch space, never a durable store — and keeping the claim is safe precisely because the claim
was never a lock: the operator's own claim is resumable. Then the `next-steps` block, with
`/charting` and this ticket's number.

## When the map closes — one memory per map, not one per ticket

**The unit of work is the whole map, not the ticket.** When the map closes, bank the
distilled conclusion of the effort. Every memory banked here is type `ruling` (importance
9, one owner project); the memory-lint hook blocks a write with no type tag.

**You draft it; @memory-writer writes it.** Draft each entry into
`<workspace>/.claude/handoffs/<flow-slug>/memory-batch.md` with every field the writer takes:
`title`, `content`, `context`, `keywords`, `type` (`ruling`), `importance` (`9`), `tags`,
`project_ids` (the one project, by id or name), `source_files` and, in a multi-repo
workspace, `source_repo` (the folder name, under the workspace, of the repo the `source_files`
are relative to; with none, the repo the memory is about). Show the user the exact text.
On a yes, add the line `approved: yes — <who/when>` to the file and dispatch @memory-writer at
`light` with that file's path. No yes → nothing is written. With no memory server installed,
the writer skips: say so. **A blocked entry** is re-drafted by you, never by the writer, then
shown and approved again: write the file anew with only the blocked entries, naming the
written ones by id.

Aim for **one** memory. Split only when one cannot hold it: memories have a size limit, and
a map spanning several repos has a different conclusion for each. Then bank a **hub**
memory carrying the effort's conclusion plus **one per repo**, and cross-link them: give
each entry a `key:` and list the others in its `links:`.

**On the solo path, that memory is the seam's memory one:** *what this project is and who
it is for*, in one paragraph. `/bootstrap` checks that it exists and does not write it
again.

**Never one per ticket.** That is a second copy of what the tracker already holds, free to
drift from the first. The tickets are the record; the memory is the conclusion.

**The settled names, where no later stage writes them** — off the solo path, on a repo that
already has a `CLAUDE.md`. Show the lines that survived the prune. On a yes, dispatch
general-purpose at `light`, with `tdd: not applicable — docs`: it writes only that
`CLAUDE.md`, adds the lines it does not already hold, keeps every other line and runs no git.
Then a second general-purpose at `light`, read-only, checks that the diff adds only the shown
lines.

## Stop condition

Three ways a map can stop. Work out which one you are in before you say anything.

**Done.** The frontier is empty *and* no tickets are open — every question resolved,
ticketed, or ruled out of scope, and nothing left to decide before someone goes and does
the thing.

Off the solo path, a map that never had a ticket is not Done, because an earlier post may have
stopped part-way. Say so and stop.

On the solo path, two more checks come first:

- **The tail exists and is closed.** A map with no tail is not Done: create the tail now, as
  one poster batch (the two tickets, and the edge `#{<key>}` joins), and carry on walking.
- **Sweep the closed resolutions for owner-only setup** that `/bootstrap` needs — ask for
  *the whole graph* and read the comments. Each action handed to a person that is not
  already a ticket becomes a `task` under the map, claimed to them: one poster batch, the
  `create ticket` item with a `key:` and the claim item naming `#{<key>}`. The map is then
  **not Done** until those close: the operator's own are walked like any ticket, and one only
  somebody else can do leaves it **Stalled**, below.

**A Done map hands over, solo path only.** Its closing comment ends with the line
`next: /bootstrap, in a fresh session`. Then open one task titled exactly
**Run /bootstrap (fresh session)**, unless one is already open — claimed to the owner, and
**not** linked to the map, so the map still counts Done. On a local-markdown map no file can
be unlinked: it is an ordinary file in `issues/`, and the map's `State: closed` line is what
keeps it Done. `/bootstrap` finds it by that title
and closes it. Without it, nothing open on the tracker says what comes next. The closing
comment, the `create ticket` item for the task (with a `key:`) and its claim item (naming
`#{<key>}`) make one poster batch; closing the map is its own explicit `close #<map-id>`
item in that batch, shown and approved like any batch with a `close` item (a local `map.md`
is closed as below instead).

**An adopted map hands over to `/adopt` instead.** When the map's Notes carry an `Adopted:`
line, the code already exists: the closing line reads `next: /adopt, in a fresh session`, and
the task is titled exactly **Run /adopt (fresh session)**. `/adopt` does the setup and never
scaffolds; [`/adopt`](../adopt/SKILL.md) finds the task by that title and closes it.

**Closing the map — Done or Abandoned.** A wrapping command closes by its own sequence. Walked
by this skill, the close is one poster batch: the closing comment on the map, gist first, and an
explicit `close #<map-id>` item, shown and approved. A solo Done map's is the handover batch
above; any other Done map has no handover task. Where the map is a local `map.md`, drop the
close item and, once the rest has posted, write `State: closed — <done|abandoned>, <date>` as
its first line, inline: it is your own state. Then bank the memory (*When the map closes*).

**Stalled.** Nothing is takeable but tickets are still open, because each waits on somebody
else: a claim naming someone else, or a blocker that does. A claim the operator left on never
counts. This is **not** done. Name each blocked ticket and who owns the thing it waits on.
That owner is the ticket's claim, which is why you wrote one. Never report a stalled map as
finished, and never stamp it closed: the day the blocker clears it has to be pickable again.

A stalled map has one move that refills the frontier: open a single `grilling` ticket asking
*proceed without X, or wait?* — one poster batch. A handoff claim that has gone stale is the
signal to do it, a `task` the operator has long held included. Opening it changes the
frontier, so regenerate the picture after.

**Abandoned.** The destination turned out not to be worth reaching. Only the human calls this,
at any point. This is a finished map, and the cheapest possible outcome — the one charting
exists to make affordable. Close it as above; the closing comment says the map was abandoned and
what was learned.

**All three end with the `next-steps` block, and they need three different next steps.**

- **Done** — the memory ids the close produced, and the stage that takes over from the map. On
  the solo path that is `/bootstrap`, in a fresh session, because it re-reads the whole map,
  with the handover task linked by id — or `/adopt` when the Notes carry `Adopted:`. Off the
  solo path, what the destination says happens next, or nothing to run.
- **Stalled** — no command to run, and saying so is the point. What the user does *today*:
  chase the owner you named, or say yes to the one `grilling` ticket that refills the frontier.
- **Abandoned** — nothing left to run, and where the record is. The cheapest outcome is still
  an outcome, and it gets an ending like the other two.
