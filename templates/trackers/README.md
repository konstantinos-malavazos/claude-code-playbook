# Tracker adapters

**A skill never names a tracker.** It states an intent in the vocabulary below. Exactly
one adapter doc — installed at a fixed path — answers it. One tracker in context, never
four.

Copy the adapter you use to **`~/.claude/tracker.md`** and fill in its `<PLACEHOLDERS>`.
That path is fixed on purpose: it is what lets a skill write *"ask the adapter for the
frontier"* without knowing, or caring, which tracker is underneath.

```
   a skill                the one installed adapter            your tracker
   ───────                ─────────────────────────            ────────────
   "give me the      ──►  ~/.claude/tracker.md            ──►  gh / jira / files
    frontier"             (a copy of ONE file below)
```

## The set

| Adapter | File | solo | team |
|---|---|---|---|
| GitHub | [`github.md`](github.md) | ✓ | ✓ |
| Jira | [`jira.md`](jira.md) | | ✓ |
| Local markdown | [`local-markdown.md`](local-markdown.md) | ✓ | |
| GitLab | [`gitlab-shape.md`](gitlab-shape.md) — **a shape, not an adapter** | ✓ | ✓ |

GitLab ships as a documented *shape*: the verbs are stated, the commands are left to you.
Its API docs are demonstrably wrong about blocking, and nothing in it could be verified
live. Shipping commands nobody has run is worse than shipping none. See that file for
what to watch for.

## The vocabulary

Every verb works on **every** adapter. Where a tracker lacks one natively, the adapter
fakes it and the calling skill is never told, so no skill ever branches on which tracker
it is running against.

| | Verbs |
|---|---|
| **Small** | create · read · list · comment · close · reopen · edit body · link child to parent · label · claim · mark blocked · *is this blocked?* · retitle · delete a ticket |
| **Composed** | *the frontier* — the open, unblocked, unclaimed children of a parent<br>*the whole graph* — every child **of a parent, or of a named set of tickets**, with its state, claim, blockers, body and comments |

Fourteen small verbs and two composed verbs.

**`delete a ticket` is the verb that tests the faking-it rule hardest.** On local markdown it
is `rm`. On GitHub it is a real, admin-only, irreversible delete. On Jira there is usually no
delete tool at all and the adapter substitutes a close plus a label. One sentence in the
charting skill — *"delete or rewrite tickets the decision invalidated"* — therefore means
three different operations. That is exactly the work a verb contract exists to absorb.
Whichever it is on your tracker, **a burned number is never reused.**

**A composed verb earns its place on one test:** the cheapest way to answer it genuinely
differs per tracker, and every caller wants the same answer. Both pass it. *The frontier*
is one API call on GitHub and a directory scan on local. *The whole graph* is one GraphQL
call on GitHub and one directory read on local. The obvious client-side assembly is
a request per ticket, and a view too expensive to regenerate stops being regenerated and
quietly becomes a second store.

**The whole graph's two scopings are one verb, and the second passes the same test on the
same grounds — by measurement.** A named set exists because not every graph has a parent:
a backlog of work units is deliberately parentless, and it wants the identical picture. On
GitHub, a dozen units the plain way is `read` twice each plus one blocked-by call per unit,
because the REST summary is counts — **about 36 requests**. Aliased into one GraphQL query
it is **one request, 0.545 s**, every field including the `blockedBy` edges. Same answer
back, same collapse in cost, so it is a second scoping and not a second verb: the contract
counts verbs by **what comes back**.

**An adapter must return the blockers themselves, not a count of them.** GitHub's REST
payload offers only a count, which is enough for *is this blocked?* and useless to anything
drawing the graph, so the two verbs need different endpoints on the same tracker. Whoever
writes an adapter answers *by what?*, never just *how many?*

**And each blocker comes back with its state, because an edge alone is the rotten answer
this contract already refuses.** *Blocking is a question, not an edge* — see below — and a
whole graph that hands over `blocked by: 58` has handed over the edge and left the question
open. Under the parent scoping the caller could still answer it, by accident: every blocker
of a child is another child, so the graph is closed under blocking and the blocker's state
is already in the payload. **A named set is not closed under blocking.** Its blockers can
sit outside it, the lookup finds nothing, and the caller's only safe default — treat what
you cannot find as open — draws a ticket blocked by something that closed long ago.
Verified on this playbook's own tickets, where the picture said *blocked* and the tracker
said takeable. **So the answer travels with the edge, on both scopings.**

### One definition — `read` means the ticket *and* its comments

**The answer to a closed ticket is not in its body.** The body holds the question. The
resolution comment holds the decision. A `read` that returns the body alone hands back the
question and silently drops the answer. Every *go and see what that ticket decided*
instruction in this playbook rests on this one verb.

Measured on a real map: reading ticket #12 returned **2,224 characters of question and 0 of
answer**, while its resolution comment held **14,193**.

So `read` is *defined* to include the comments. It is **not** a fifteenth verb: where a
tracker needs two calls to satisfy it, the adapter makes both and the caller never finds
out. Same faking-it rule as everything else here. This never surfaced on local markdown,
where the question and the comments live in one file and the defect is invisible.

`read` also returns the ticket's labels and its parent, where it has them.

### Three rules the vocabulary depends on

**Blocking is a question, not an edge.** The verb is *"can I start this right now?"*, and
the adapter goes and checks. A stored `Blocked by:` line is a claim about the past — it
still says *blocked* after the blocker closes. Demanding the edge accepts a rotten answer;
demanding the answer forces a check.

**The claim is advisory, not a mutex.** No tracker here can give you a lock. GitHub
silently no-ops an assignee write when the caller lacks push access *and still returns
success*. A local claim in one checkout is invisible from another. Claim, then **read the
claim back**. Treat a lost race as a nuisance to resolve out of band, not a
correctness bug.

**Identity is a stable id. Titles are decoration.** Retitling is normal and must never
break a link.

## Writing to a tracker: ask about the audience, not the tracker

`PHILOSOPHY.md` §5 used to say *never write to Jira without approval*. The real rule is
about **who can see it**:

> **Ask before writing anywhere other people can see it.**

Each adapter declares whether its tracker is a shared place. Three cases the old rule
could not tell apart:

| Situation | Shared? | Rule |
|---|---|---|
| Corporate Jira | yes | ask, with the exact payload shown first |
| Private personal repo | no | write freely |
| **Public personal repo** | **yes** | **ask** |

That third row is the one neither *"it's Jira"* nor *"it's GitHub"* could answer. It is
the common case for a solo builder working in the open.

Each adapter must also carry a `**Ticket reference form:**` line, saying how a ticket id is
written in text. On an adapter without it, `@poster` blocks every batch that holds an id
placeholder.

## Installing one

1. Copy one file above to `~/.claude/tracker.md`.
2. Fill in its placeholders.
3. Point your global `CLAUDE.md` at it, so it loads with every session.

Setup step 5 in [`../../docs/shared/03-setup.md`](../../docs/shared/03-setup.md) walks
through it.
