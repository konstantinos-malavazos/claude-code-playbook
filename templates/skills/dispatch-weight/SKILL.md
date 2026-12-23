---
name: dispatch-weight
description: >-
  The single classification rule for how much model and effort ONE dispatch gets. Emits one
  of six tiers (trivial, light, standard, heavy, deep, critical) plus a one-line reason naming
  the criterion that fired, and the dispatcher takes model and effort together from that
  tier's one ladder row. Also holds the approval, no-silent-repeat and pin-minimum rules.
  Auto-loads whenever an agent is about to hand work to an implementation specialist or a
  pipeline agent, or is writing the plan/verdict/fix-plan that another agent will dispatch
  from. Triggers on "weight", "tier", "effort", "which model", "escalate", "dispatch the
  specialist", "re-pass", "REQUEST CHANGES", "model escalation", "no specialist", "fallback
  persona".
---

# Dispatch weight

You classify **the change that is about to be made**, on **one dispatch**, for **one
agent**, into one **tier**. The dispatcher then sets model and effort from that tier's one
row of the ladder below. You do not classify the ticket, and this skill never sets anybody's
frontmatter `model:`.

The reasoning behind this rule — why step count and not token price sets the bill — is
[`docs/shared/07-the-flows.md`](../../../docs/shared/07-the-flows.md), *Dispatch tiers:
model and effort from one ladder*. This file is the rule itself, so that every dispatch site
runs the same one.

---

## The unit is a dispatch, not a ticket

A track is dispatched more than once: the first pass, a re-pass for every `REQUEST CHANGES`,
a drift fix after an alignment gate, a QA bounce-back weeks later. **Each of those is its own
classification**, made from what that dispatch has to do — not inherited from the last one.

A tier written once on a plan and reused is the common failure. It covers the first pass
and silently misses every re-dispatch, and the re-dispatch after a failed review is the one
that most needed it.

A fix pass is classified on **what the fix must do**. Whether it may then run lower than the
last pass is not the classifier's call: the no-silent-repeat rules below decide that, and
they ask the user.

---

## The output

One block, wherever the dispatching agent will read it:

```
tier: <tier> (<model>/<effort>) — <breadth|depth>: <the criterion that fired, in one clause>
cause: agent | not-agent        (fix passes only)
needs-user: yes — <why> | no
```

The reason is not decoration. It is what makes the thresholds auditable later, and a tier
nobody can audit drifts. Name the criterion, not the feeling: *"3 callers on a changed
signature"*, never *"this looks tricky"*.

The six agents that write a tier — planner, fixer-planner, repo-reviewer, release-reviewer,
aligner and test-planner — write exactly this shape. The key word is `tier:`.

---

## The ladder

**Ladder version: v1.** Any change to a row bumps the version, and the `Dispatched:` line carries it.

| tier | model | effort |
|---|---|---|
| trivial | haiku | high |
| light | sonnet | medium |
| standard | sonnet | high |
| heavy | opus | medium |
| deep | opus | high |
| critical | opus | xhigh |

**Model and effort always come from the same row.** Every dispatch sets **both**
explicitly. A `model` or `effort` given at dispatch time overrides the agent's frontmatter;
an omitted one falls back to the frontmatter, then to the session
([sub-agents doc](https://code.claude.com/docs/en/sub-agents)). So omitting either one hands
that dial to whoever happens to be running the session.

**`low` is never used, and `haiku` never runs below `high`.** A `haiku` pin with a lower or
missing effort still dispatches at `high`.

Model rank: `haiku` < `sonnet` < `opus`. The model is written as the family alias, which
resolves to the newest version; never a full model id.

---

## Classify: tier = the higher of two readings

**Breadth** — how much the dispatch touches. It reads `standard` when the dispatch

- touches **more than 3 files**,
- spans **more than one repo**, or
- changes a **shared contract or signature with multiple callers** — **2 or more**, counted
  with Serena's `find_referencing_symbols`, never a grep.

Otherwise `light`, or `trivial` for a lookup or a mechanical one-file change. **Breadth alone
tops out at `standard`.** A twelve-file rename is breadth, and stays on `sonnet`.

**Depth** — how much judgement the dispatch needs. It reads `heavy` or above when the
dispatch

- has to work around a **placeholder seam** left by a deferred decision,
- has an **unclear root cause**, or
- has to make a **design call**.

`deep` is for a depth reason that is also wide or that reopens a design; `critical` is for a
change whose mistake would be expensive to undo and hard to see. **The opus tiers need a depth
reason.** An opus row with no depth criterion named is a classification error.

Tune the lists to your team; they are a starting point, not scripture. Keep them **here**, in
this one file, when you do.

### Depth and breadth signals that only exist on a fix pass

A re-pass, a drift fix and a QA bounce-back also read:

- **any** finding at **contract/schema tier** — it changes a shape another track, repo or
  stored record depends on → depth, at least `heavy`;
- **any** finding that says the **design** was wrong rather than the details → depth, `deep`
  (so it always asks);
- the reviewer raised several findings against one track — **3 or more** → breadth, at most
  `standard`.

A one-file change that reopens a design decision is a deep dispatch; a twelve-file rename is
not.

### A fix pass the agent did not cause

When the fix is needed for a reason that is not the agent's fault — a missed scope, a spec
that was silent, an unclear requirement — and it now classifies **lower** than that agent's
previous tier, it is **never lowered on its own**. Write `cause: not-agent` and
`needs-user: yes — <why the fix now looks lower>`, and offer the choice: keep the last tier,
or scale down.

---

## Invariants

**1. Asymmetry — borderline goes to the higher tier.** A tier is a guess made before the work
starts. Being wrong upward costs one expensive run. Being wrong downward costs a run that
thrashes, plus the review that catches it, plus the re-pass. Guess up.

> Skip this and the cheap direction starts winning ties, which is exactly the direction
> whose failures are invisible in the output.

**2. No silent repeat.** Every repeat of a dispatch asks the user first, showing why the pass
failed and the proposed tier.

- **The agent is at fault** (its pass came back red, incomplete, or with findings against its
  own work): propose **one tier up, for that agent only**, with `cause: agent` and
  `needs-user: yes`.
- **The agent is not at fault**: ask, by the rule above — keep the last tier or scale down.
- Never repeat a dispatch, and never step one up, without the ask.

> Skip this and a loop that is not converging spends a strong model's budget in the dark,
> and the person paying finds out from the bill.

**3. A pin is a minimum.** An agent's own frontmatter `model:` (and `effort:`, if it states
one) never lowers a dispatch; it can only raise it.

- **The pin's row** is the lowest row with the pinned model (and the pinned effort, if it
  states one). **The dispatch uses whichever of the pin's row and the tier's row sits higher
  on the ladder.** Example: an agent pins `haiku`/`high` (row `trivial`); the tier is
  `standard` → dispatch `standard`, `sonnet`/`high`.
- **A model-only pin is a model minimum.** When the tier's model is below the pin, take the
  lowest row at or above the tier whose model equals the pin, so effort comes from that row.
  Example: tier `standard` (`sonnet`/`high`) on an `opus` pin → `heavy`, `opus`/`medium`;
  tier `deep` on the same pin → `deep`, `opus`/`high`.
- **A pin that cannot be ranked** — any model outside `haiku`, `sonnet`, `opus`, for example
  `fable` — is not compared. Dispatch the tier's row and report the pin. Example: a
  `model: fable` pin with tier `light` → dispatch `light`, `sonnet`/`medium`, and say in the
  hand-back that the pin was not ranked.

> Skip this and a per-dispatch heuristic quietly overrules a decision somebody made who
> knew the agent — and it does it silently, once per dispatch, forever.

**4. Approval.**

- **Runs without asking (the notice is still printed):** `trivial`, `light`, `standard`. Also any dispatch at or below its approved tier, where the approved tier is either a plan-gate tier or a flow's starting tier from `dispatch-weight` for that role's initial pass in a flow that dispatches it (outside such a flow, a starting tier approves nothing). Also `pass: continue N`.
- **Always asks first:** `deep` and `critical`; any step up; every repeat (no silent repeat); any dispatch above its approved tier; and **`heavy` outside an approved plan**, meaning a heavy dispatch that no plan gate and no starting tier approved (ad hoc, or mid-flow beyond the plan).
- Borderline goes to the higher tier.
- There is no switch that turns asking on or off for a whole session.

The plan file records them as one `approved tier:` line per track. A subagent cannot ask the user, so every ask is a `needs-user:` field in its handoff, and the orchestrating session turns it into the question.

---

## Pipeline dispatches: starting tiers

Every pipeline role starts here unless the plan or the user says otherwise. Tier names only;
the ladder above gives model and effort.

- ticket-analyzer, repo-gatherer, serena-lookup: trivial (their pin).
- context-gatherer (all modes), test-planner, tester, integration-tester, project-surveyor,
  and research agents (the ones pitch, adopt and add-feature send out included): standard.
- Land memory drafter (`general-purpose`, read-only): standard.
- The end-of-day transcript miner and the memory gardener (both `general-purpose`):
  standard.
- integrator, and `/resume-ticket`'s status digest: light.
- `@git-operator`, `@memory-writer`, `@poster`: light.
- planner, fixer-planner, map-reviewer, pitch-judge, decision-steward, release-reviewer:
  heavy (a design call, a root cause or a verdict is depth).
- `@planner` in SPEC mode: heavy.
- aligner: standard; heavy on shared-contract drift.

These starting tiers count as approved for that role's initial pass (invariant 4), so they run without asking unless one is `deep` or `critical`.

## Reviewer tier

- The reviewer tier for a repo is the **highest tier any track in that repo ran at**, minimum
  `light`, capped at `heavy` unless a track in that repo ran `deep` or `critical`. A diff that
  changes a contract or schema makes it at least `heavy`.
- The planner proposes it in its `Tier request`, and it is approved at the plan gate with the
  track tiers.
- The session re-checks it against the real diff before the review dispatch. If the diff
  raises it above the approved tier, that is a `needs-user:` ask, like any other dispatch
  above its approved tier.
- The judge's tier is the highest per-repo reviewer tier, and at least `heavy` when more than
  one repo changed.

Review always runs; only its tier scales with the diff.

---

## For whoever dispatches

**This section is not addressed to the classifier.** The classifier emits a tier and stops.
It lives here because this file is the one thing already loaded at the moment a dispatch is
made, so it is the only place a dispatching agent is guaranteed to read.

**Every row sets model and effort, and every dispatch sets both.** An agent with no pin
inherits the session's model and the session's effort, so "set nothing" would silently hand
the dispatch whatever the session runs at. Apply invariant 3 for an agent that pins.

### One dispatch, one area

**An area is one piece of code plus its own tests.** A track that covers more than one area
is too big for one agent: it fills the agent's context, and a full context answers worse
without saying so. The **planner** splits such a track into parts before the plan gate, each
part one area, run one after another, and each weighed on its own — splitting never raises a
tier. The user approves every part's tier at the gate.

For example: installer code with its own suite is one area; a second suite in another
language is a second area, so that track becomes two parts.

**An agent that runs out of room anyway** stops at a clean point and writes, in its handoff,
what is done and what is left. The dispatcher sends the rest to a fresh agent **at the same
tier, never higher, without asking**: that work and that tier were already approved, and
nothing failed. Its line says `pass: continue N`. A part that ran out of room because it
*failed* — the same step tried again and again — is a failed pass, not a continuation, and
invariant 2 applies.

**A planner that asked for data** is continued the same way. When it ends with a
`## DATA REQUEST`, the gatherer that fills the request and the planner sent again both say
`pass: continue N`.

### The dispatch notice

Before every dispatch, print one line to the user:

`→ <agent>[ (<repo>)] · <model>/<effort> · tier <tier> — <criterion> · pass <pass>`

Example: `→ @planner · opus/medium · tier heavy — design call · pass initial`.
`(<repo>)` appears only when the run spans more than one repo. A dispatch that asks first
prints the notice after the user says yes.

### The `Dispatched:` line

Every dispatch prompt carries one fixed line, and the dispatched agent copies it verbatim as
its handoff's **first line**:

```
Dispatched: <model>/<effort> (tier: <tier> — <breadth|depth>: <criterion>; pass: initial|continue N|review-fix N|drift-fix N|fix N|re-plan N|spec-edit N|resume N|re-sweep N; ladder: v1)
```

- **`<model>`** is the family alias you set on that dispatch, and **`<effort>`** is the
  effort of the same row — after invariant 3, so it is what actually ran. Never a full model
  id.
- **`<criterion>`** is the one the classifier named.
- **`pass`** is `initial` on the first dispatch of a track, `continue N` on the Nth agent
  that finishes a part an earlier one ran out of room for (or on the Nth round after a
  `## DATA REQUEST`), and `review-fix N`, `drift-fix N` or `fix N` on the Nth fix pass of that
  kind. The first QA fix is `fix 1`, never `initial`.
- **New input**, not a failed pass, gives three more, each counted from 1: `re-plan N` when
  the planner revises an existing plan, `spec-edit N` when SPEC mode runs again on the
  user's edits, and `resume N` when a resumed run sends another role again for what changed.
  These are not repeats: the approval rule applies as written, so a `heavy` re-plan asks.
- **`re-sweep N`** is a closing review run again after its findings were dealt with. It is a
  repeat, so it asks (invariant 2).
- **`ladder`** is the version line under *The ladder*.

Filled example:

```
Dispatched: sonnet/high (tier: standard — breadth: touches 5 files in one repo; pass: initial; ladder: v1)
```

The layer specialists, the slice layer specialists, the integration tester, the test-planner
and the tester copy it as their handoff's first line; the repo-reviewer reads it from each editing handoff
to learn the tier each track ran at. `@git-operator`, `@memory-writer` and `@poster` start
each section they append with it, and the memory gardener puts it first in its `.md` report.
One fixed line, in one place, is what makes the tiers auditable with a single grep across
handoffs.

---

## No specialist — the fallback dispatch

**This section is not addressed to the classifier either.** It is for whoever dispatches,
and it lives here for the same reason as the section above: this file is already loaded at
the moment a dispatch is made.

**When it applies.** The track's dedicated agent file does not exist in the target repo:
`<repo>/.claude/agents/<layer>-specialist.md`, or `slice-<layer>-specialist.md` for a slice.
That happens when no chain is declared, /adapt-to-stack never ran, the chain does not cover
the layer, or the change is a one-off outside the chain. **If the file exists, dispatch that
specialist as usual: an existing specialist always wins.** On a partial chain, only the
uncovered layers fall back.

> A file that is on disk but that the Agent tool reports "not found" is not a fallback case.
> It has one of two causes. It was generated after this session started, and agents load at
> session start: that is /adapt-to-stack's restart rule. Or its `name:` line still holds a
> placeholder, and a restart does not fix that. Either way, stop and say so.

**Ad hoc (no plan).** There is no `planner.md` and no ticket: the inputs are the brief, and
the handoff is `handoffs/<subject>/<layer>-specialist.md`. The agent makes no git change:
the session drafts the commit message from `commit-conventions`, and `@git-operator` commits
by the commit rules below. Everything else below applies, the stated `tdd:` line included.

**The persona.** Dispatch `general-purpose`. The **first line** of the prompt is a role
line, for example *"You are a senior <backend | frontend | database | …> engineer
specialised in <language / framework / layer>"*. Choose it **per dispatch**, from the
work-unit, the files it touches and the stack the repo's `CLAUDE.md` names. It is never a
fixed default and never left out. It is a line in the prompt only: write no agent file for
it. The prompt follows the seven-part brief in `orchestrator-mode`; its Limits part carries the commit rules below.

**The `tdd` instruction.** The prompt says: *"Use the `tdd` skill: write the failing test
first. For a bug, that is the test that reproduces it. Then make it pass."* It applies to new
behaviour and to bug fixes. It is **not applicable** only to work with no testable
behaviour: docs, config, pure prose or templates, and generated files. The prompt always
names which case it is, as `tdd: applies` or `tdd: not applicable — <case>`, so a skip is a
stated decision and never a silent one.

**Everything a specialist dispatch carries, the fallback carries too:**

- **Its inputs, read first.** The plan file the planner wrote (`planner.md`): this track, the
  confirmed `## Testing seams` and the final commit message. The upstream layer's handoff:
  the contract the agent must honour. **On a slice**, the upstream handoffs are the ones
  already in this slice's directory, and the agent also reads its work-unit
  `slices/slice-<N>.md`: the slice's scope, acceptance criteria and verify seam.
- **The tier**, classified and approved exactly as for a specialist track, with model and
  effort set explicitly from its ladder row. If the fallback agent pins a `model:` of its
  own, that pin is a minimum (invariant 3).
- **The `Dispatched:` line**, from the section above.
- **Code access.** Tell the agent to load the `code-access` skill — a `general-purpose`
  agent has no `skills:` preload — and paste that skill's `## Dispatch paragraph` with
  `<live tools>` filled.
- **Build and verify.** The repo's `CLAUDE.md` build and test commands. The agent does not
  hand back until `get_diagnostics_for_file` is clean on every file it touched, the build is
  green and the tests pass.
- **The commit rules**, from `commit-conventions`: the planner's final commit message,
  amend-as-you-go, one commit per repo (but for that skill's pushed-branch exception),
  explicit paths, never push, never commit AI-infra files. **On a slice**, carry the slice overrides instead: check the expected slice branch
  before the first write, commit freely, and leave the collapse to one commit to the
  integrator.
- **The handoff, at the path the missing specialist would have written:**
  `handoffs/<TICKET-ID>/<layer>-specialist.md`, or
  `handoffs/<TICKET-ID>/slices/slice-<N>/<layer>-specialist.md` on a slice. The next layer,
  the aligner and the reviewers then find it where they already look. The `Dispatched:` line
  is its first line and the `Serena calls:` line its last.
- **On a fix pass**, act only on the findings tagged `[<repo>/<track>]` for this track.
- **The efficient-reasoning paragraph**, verbatim, **if the user's CLAUDE.md has one**.

---

## You must NOT

- Set, suggest or write a `model:` value into anybody's frontmatter. You emit a tier; the
  agent that dispatches reads model and effort from its ladder row. This skill never writes
  anybody's `model:` frontmatter.
- Classify the ticket, the track's history, or how hard the last pass was.
- Reuse a tier from a previous dispatch instead of making a new one.
- Emit a tier with no reason line, or an opus tier with no depth reason.
- Approve your own `deep`, `critical` or above-approved tier: that is a `needs-user:` ask.
- Lower a fix-pass tier without the ask.
- Repeat a dispatch silently.
