# 08 — The `/start-ticket` pipeline, step by step

This is the flagship flow generalized. The tracker is never named. The installed adapter
at `~/.claude/tracker.md` answers for it (see
[`../../templates/trackers/README.md`](../../templates/trackers/README.md)). Substitute
your layer specialists for the implementer steps, and your git host for "MR/PR".

---

## Roles at a glance

| Step | Agent | Scope (tools) | Output |
|---|---|---|---|
| 1 | `ticket-analyzer` | tracker read only | `ticket-analyzer.md` — structured brief |
| 2 | `context-gatherer` — or, on 2+ repos, one `repo-gatherer` per repo then `context-gatherer` in stitch mode | memory + Serena, read only | `context-gatherer.md` — distilled (or stitched) brief + blast-radius flags |
| 3 | `planner` | Serena read + branch creation; **no memory writes** | `planner.md` — plan, track allocation, final commit message, branch |
| 3b | grilling gate — the tier gate | (human) | answers or **deferred** open questions; approved tiers and the final-review choice |
| 4 | layer specialists (in chain order) | **Serena edit** + build/test in their repo | code + `<layer>.md` handoff |
| 4b | `aligner`, chain mode — only when 2+ layers touched | Serena read; writes only handoff files | `aligner.md` — `ALIGNED` or `DRIFT FOUND` |
| 5 | `repo-reviewer`, one per touched repo | Serena read, run tests; **comments only**, delta-scoped | `repo-reviewers/<repo>.md` — per-repo verdict + MR description + proposed re-pass tiers |
| 6 | `release-reviewer`, the judge — optional, run when the gate chose it | cross-repo Serena read; **comments only** | `repo-reviewer.md` — FINAL verdict + re-pass tiers |
| 7 | orchestrator + human | — | up to five `gotcha` memories + one linked `feature` memory, which `@memory-writer` writes after you approve the text; `@git-operator` pushes the branch where allowlisted; `@poster` posts the closing comment you approved; you open the MR/PR |

Handoffs live in `<workspace>/.claude/handoffs/<TICKET>/` as scratch space. They stay
until you delete them, and they are never a durable store.

Every step from 2 onward is bound by the same rule: **Serena is the only sanctioned way
to read code, and the only sanctioned way to change it** (see
[04](04-serena.md#mandatory-not-preferred)). Steps 2, 3, 5 and 6 read through it. Step 4
*writes* through it.

---

## Step 0 — orchestrator mode

The session loads the `orchestrator-mode` skill first, and it holds for the whole run. The session does only the gates, small gate reads, memory reads and its own notes. Every other step is a dispatch, including the session's own git changes, the memory writes and the tracker writes. Pipeline agents keep the git their charters give them: the planner cuts the branch and the specialists commit.

## Step 1 — Analyze (`@ticket-analyzer`)

Fetch the ticket, parse summary + acceptance criteria + any linked spec. Write a
structured brief. **No** code or memory lookups here. That's the gatherer's job, scoped
to the terms this brief surfaces. Keeping analysis separate keeps each context focused.

## Step 2 — Gather context (`@context-gatherer`)

The expensive step, done in a **throwaway context**. Query memory for everything related
to the topic/component. Use Serena (`find_symbol`, `find_referencing_symbols`) to map the
blast radius (who consumes the thing you're about to change), semantically, not by grep.
First-pass detection of coupling and stale wiring. Distil it all into
`context-gatherer.md`. The planner reads only this, not the raw sweep.

**On a multi-repo ticket the session fans out instead.** `@ticket-analyzer`'s
`## Likely repos` decides it: one row keeps the single sweep above; two or more get one
`@repo-gatherer` per repo, dispatched in one message. Each sweeps only its repo and lists
every boundary crossing as an **outbound edge** — kind, the literal identifier the code uses,
which side, evidence, confidence. Then `@context-gatherer` runs in **stitch mode**: it joins
producers to consumers by identifier, grades each join (`code↔code` is the only fact;
`code↔memory` and `memory-only` are not), re-verifies the load-bearing joins with at most 10
Serena calls, and writes the same `context-gatherer.md`. A repo the stitch reports missing
gets **one** more gatherer round; whatever is still missing stays `[UNVERIFIED]` and the
planner raises it at grilling.

## Step 3 — Plan (`@planner`)

Consume both briefs. Do pinpoint Serena reads to finalize the design. Produce a step-by-step
plan with **Serena-verified file/symbol targets** and a **risk assessment**. Allocate work to
layer specialists in chain order, tagging each track with a **tier** and a one-line reason
([07](07-the-flows.md#dispatch-tiers-model-and-effort-from-one-ladder)), and propose the
reviewer tier and `final review: run | skip`. Decide
the **slice-count** (1 = sequential; >1 = decompose —
see [09](09-decompose-path.md)). Write the **final commit message**. Then create the feature
branch (following the new-branch workflow in the global `CLAUDE.md`, onto the branch this
repo ships from). The planner **cannot** write to memory — design only.

## Step 3b — Grilling gate (human)

Before implementation, the planner surfaces only what the **code and briefs cannot
answer**, which means genuine product/spec decisions. The gate also presents the planner's
`## Testing seams` for you to confirm, because the specialists test only at confirmed seams.
It is also **the tier gate**: you approve each track's tier, the reviewer tier, and whether
the final judge runs, and they are recorded in `planner.md` as `approved tier:` lines.
For each open question, you either answer or
**defer**. A deferral has to be managed rather than forgotten before the planner may
proceed. [`templates/skills/grilling/`](../../templates/skills/grilling/SKILL.md) owns what
that requires, including recording the open question in `open-questions.md` in the
ticket's handoff folder, numbered `Q1`, `Q2` and on. That is how `/resume-ticket` picks it
up when the answer arrives. Any placeholder left in the code for it carries
`<TICKET-ID> Q<n>`, so a resume also finds it by searching the branch, even when the file
is out of date. An answer that changes the design sends the planner back to re-plan
(`pass: re-plan N`); it is `heavy`, so the session asks first.

## Step 4 — Implement (layer specialists, in chain order)

Each specialist reads the planner + upstream-layer handoffs, implements its layer, runs
the local build/tests, and commits with **amend-as-you-go** so the branch stays **one
commit per repo**. It writes its own handoff (e.g. the contract the next layer must
honour). If two or more layers were touched, `@aligner` runs in **chain mode** before review:
the alignment gate checks they agree (column names ↔ field names ↔ payload members) and
writes `aligner.md`. `ALIGNED` goes to review. On `DRIFT FOUND` the session asks you before
it dispatches the proposed fix, then runs `@aligner` again. `HALTED` stops the run. With one
layer there is no check.

**Dispatch each track on its approved tier.** Every dispatch carries one, classified by the
`dispatch-weight` skill
([`templates/skills/dispatch-weight/`](../../templates/skills/dispatch-weight/SKILL.md)) —
here by the planner, which has the plan — and approved at the gate. The tier sets **both**
`model` and `effort`, from one ladder row; a dispatch never omits either, because an omitted
one falls back to the frontmatter and then to the session. A specialist's own pin is a
minimum. The orchestrator does not classify; it reads the tier and routes. The invariants —
asymmetry, no silent repeat, minimum, approval — and why the tier rather than the pipeline
position decides this:
[07](07-the-flows.md#dispatch-tiers-model-and-effort-from-one-ladder).

**No specialist for a track.** Where the repo has no specialist file for a track, the
orchestrator dispatches the fallback instead: a role line chosen for that dispatch, the
`tdd` skill as an instruction, and everything a specialist dispatch carries — the same tier
rules included. A specialist that exists always wins. Outside a flow, the `check-code` skill
is the Serena pre-flight for such a dispatch. The one rule is the *No specialist — the fallback dispatch* section
of [`templates/skills/dispatch-weight/`](../../templates/skills/dispatch-weight/SKILL.md).

Implementation is **Serena-only**: read the target symbol with `find_symbol` and its
callers with `find_referencing_symbols`, change it with `replace_symbol_body` /
`insert_after_symbol` / `rename_symbol` / `safe_delete_symbol`, then clear
`get_diagnostics_for_file` on every file touched *before* the build. `Edit`/`Write` on
code are reserved for languages Serena doesn't index. If Serena can't act on an assigned
file, the specialist **stops and surfaces it** rather than downgrading.

## Step 5 — Review (`@repo-reviewer`, one per repo)

The session dispatches one `@repo-reviewer` per repo the branch touched, all in one message;
a single-repo ticket gets one. Each re-fetches the ticket, walks **its repo's** diff,
validates against acceptance criteria, runs the tests, checks the commit convention
(including one-commit-per-branch), and writes `repo-reviewers/<repo>.md`: a per-repo
verdict — `APPROVE`, `REQUEST CHANGES` or `BLOCKED` — plus that repo's MR/PR description.
Every finding is tagged `[<repo>/<track>]`. Comments only — never edits code, and never
dispatches another agent.

**Review always runs, at the reviewer tier** — one definition, in
[`templates/skills/dispatch-weight/`](../../templates/skills/dispatch-weight/SKILL.md),
approved at the gate and re-checked against the real diff.

**The diff is scoped to the delta, at a depth the ticket already set.** Review covers what
changed since the reviewer's own last verdict — on a first pass that's the whole branch
diff — rather than re-walking what already passed. Depth follows the tier each track ran at,
read from its handoff's `Dispatched:` line; the reviewer does not classify a second time. Where a claim can be checked instead of reasoned about —
the tests, the diagnostics, the commit count — it runs the check and reports what came
back, rather than reading the diff and inferring. The rule lives once, in
[`templates/agents/repo-reviewer.md`](../../templates/agents/repo-reviewer.md).

**A `REQUEST CHANGES` verdict carries the re-pass tier.** The reviewer has just read the
diff and written the findings, so it is the agent holding the evidence for how much the fix
needs. For each specialist it sends work back to, it runs the `dispatch-weight` skill over
**what the findings actually ask for** and proposes the result, with a `cause:` and a
`needs-user:` field. This feeds dispatch site 4, the review re-pass, the one a plan-only
tier misses.

## Step 6 — The judge (`@release-reviewer`), when run

The plan gate decides whether it runs. When it does, the session dispatches it once every
per-repo verdict is in. When it is skipped, each per-repo verdict is final, and the session
writes `repo-reviewer.md` from them. Cross-repo blast radius:
contract/payload coupling, downstream consumers, schema collisions, anything a single-repo
view can't see. It owns the cross-repo acceptance criteria and data↔app contracts, takes the
union of the deferred-decision gates, and **reconciles**: any `BLOCKED` → `BLOCKED`, else any
`REQUEST CHANGES` → `REQUEST CHANGES`, else `APPROVE`. It writes the consolidated
`repo-reviewer.md` — the **final verdict**, each finding tagged, and one re-pass tier line
per specialist: the higher of the reviewers' proposals and its own, as a proposal. On
`BLOCKED` the session stops and tells you.

A consumer tied to the producer only by a string — a topic name, a payload field, a config
key — has no symbol link to follow, so the judge clears it only on a contract test the diff
updated, or on a `search_for_pattern` sweep for that string across every indexed repo, listed
with its hits. Anything else is `UNVERIFIED`.

## Step 7 — Land

- **REQUEST CHANGES** → **the session asks you first**, showing the verdict's proposed tiers
  and causes. Then back to the relevant specialist (amend, don't add commits). The proposal
  comes from what the findings ask for — not the first pass's tier, and not a blanket
  one-tier bump. A one-line rename and a broken contract with three untouched callers both
  come back as `REQUEST CHANGES`, and they are not the same dispatch. The step up the rules
  allow is one tier, for the agent at fault only; a fix the agent did not cause asks whether
  to keep its previous tier or scale down.
- **APPROVE** → harvest the ticket's handoff text into up to five `gotcha` memories (traps
  in the code the ticket visited, outside its diff) and **one `feature` memory** (root
  cause / design / blast radius) linked to each, then you approve the exact text and
  `@memory-writer` writes it; `@git-operator` pushes the branch where
  `~/.claude/repo-allowlist` permits it; and `@poster` posts one closing comment (what
  shipped, the branch and head sha per repo) once you approve its exact text — no yes,
  nothing is posted. The comment never closes the ticket: the **human opens the MR/PR**,
  whose description ends with the tracker's closing line (`Closes #<id>` on GitHub), and
  its merge closes it. A tracker with no closing keyword gets `Ref: <id>` instead, and you
  close the ticket yourself. On more than one repo only the last repo's MR/PR, in the plan's
  repo order, carries the closing line and the others carry `Ref:`; that MR/PR merges last.
  A ticket that lives in another repo is written in full (`Closes <owner>/<repo>#<id>` on
  GitHub). The agent never merges. Push moves a branch. Merge changes the trunk. Only the
  second one is the step this pipeline keeps for a person.

---

## Why it's shaped this way

- **Analyzer ≠ gatherer ≠ planner** so no single context carries analysis + the heavy
  sweep + design at once.
- **Planner holds no memory tool and is chartered not to write code** so design stays
  free of side effects.
- **Reviewers are chartered not to fix** so review stays honest.
- **One commit per branch** so a ticket is one reviewable, revertable unit. The one exception
  is a branch that is already pushed, where a QA fix or a later chart `make` ticket adds a new
  commit, on your yes.
- **A human owns the MR/PR and the merge** so the step that changes the trunk always has a person on it.
- **Tiers approved once at the gate; light and standard run without asking; repeats, step-ups, deep and critical ask** so the cost of a run is something you chose, and a
  pass that failed never spends again without you.

[`examples/ticket-flow-walkthrough.md`](../../examples/ticket-flow-walkthrough.md) narrates
one invented ticket through all seven steps.

---
> **Last verified against:** Claude Code `2.1.226` — August 2026
