# 07 — The flows (pillar three)

A **flow** is a slash command that orchestrates a chain of **scoped specialist agents**.
This is the part that makes the setup a *way of working* rather than two clever MCP
servers. Each flow encodes a repeatable process so you type one line instead of
re-driving the same ten steps by hand.

---

## The design ideas behind every flow

- **Sequential implementation chain.** A change moves through your stack in a fixed
  order (your `schema → service → consumer` equivalent). Flows execute that order.
- **Retrieval is offloaded.** A throwaway gatherer context does the large memory + code
  sweep and hands the planner a *distilled brief*. Cheap planner, focused design.
- **Each agent is scoped.** The analyzer reads the tracker, not code; the planner designs
  and does not write code; reviewers report and do not fix. That is a charter, not a lock:
  most agents hold `Write`/`Edit` for their own handoff files. The hard guarantees are the
  hooks (below). Scope = cheap + focused.
- **Handoffs are files, not chat.** Agents pass context through
  `<workspace>/.claude/handoffs/<TICKET>/<agent>.md`, which are **scratch space: they stay until you delete them, and they are never a durable
  store**. In-flight noise never pollutes durable memory.
- **A reviewer every time, scaled to the diff, fanned out by the session.** One
  `@repo-reviewer` per touched repo, in parallel, works in-repo (diff, acceptance criteria,
  tests), at a tier scaled to what changed. Then, where the plan gate chose to run it,
  `@release-reviewer`, the judge, checks cross-repo blast radius (contract/payload coupling,
  downstream consumers, schema collisions) and reconciles the verdicts — the judge is
  optional. No agent dispatches another; the session does all of it, and gathering fans out
  the same way.
- **One commit per branch per repo.** Amend-as-you-go; the reviewer asserts it. One exception,
  a branch that is already pushed, and only on your yes: a QA fix adds a new `fix(...)` commit
  in each QA round, and a later chart `make` ticket adds a new commit.
- **Every flow ends by saying what the human does next.** A stop condition says what the
  agent must not do; a report says what landed. Neither is a next step. Every terminal
  point ends in one four-field block — what landed and where, what is the user's, the literal
  next command with its argument filled in, and whether it runs in this session or a fresh
  one — defined once in
  [`templates/skills/next-steps/`](../../templates/skills/next-steps/SKILL.md).
- **Guardrails are hooks, not trust.** Push is blocked unless the repo is allowlisted. The
  tracker is read-only. AI-infra files are never committed, **except the repo's own
  `CLAUDE.md` and the generated `.claude/agents/` and `.claude/skills/`, which a fresh
  clone needs**.

---

## The flagship: `/start-ticket <TICKET-ID>`

Turns a ticket id into a reviewed, single-commit branch.

```
@ticket-analyzer      tracker → structured brief (no code/memory lookups)
        │
   {how many repos?}
        ├── one:  @context-gatherer   large memory + Serena sweep in a THROWAWAY
        │                             context; writes a distilled brief; read-only
        └── 2+:   @repo-gatherer × N  one per repo, in parallel → outbound edges
                  → @context-gatherer (stitch mode) joins them into ONE brief
        │
@planner              consumes briefs → design + track allocation + branch;
        │             flags "decompose?" for very large tickets
   grilling gate      ask the human ONLY what the code/brief can't answer,
        │             confirm the plan's `## Testing seams`, and approve the
        │             tiers and the final-review choice (run | skip)
        │             (open questions can be deferred — see below)
   {decompose?}
        ├── slice-count = 1 (the ~95% default):
        │     <layer-1 specialist> → <layer-2 specialist> → <layer-3 specialist>
        │     (sequential; ONE commit) → @aligner, chain mode (if 2+ layers touched)
        │
        └── slice-count > 1 (large ticket): see 09-decompose-path.md
              /to-spec → /to-tickets (slice board → human approves)
              → slices one at a time, each on its own branch → @aligner → @integrator
              → @integration-tester
        │
@repo-reviewer × N    one per touched repo, in parallel: diff, acceptance
        │             criteria, tests, commit convention → per-repo verdict
@release-reviewer     the judge, if approved: cross-repo blast radius, reconciles
        │
   verdict ── BLOCKED ──► stop, tell the human
        ├──── REQUEST CHANGES ──► back to the specialists
        └──── APPROVE ──► you approve the exact text, then ≤5 gotcha memories + ONE
                          linked feature memory are written and one closing comment
                          is posted (the comment never closes the ticket)
                          ──► the branch is pushed where allowlisted
                          ──► YOU open the MR/PR; on GitHub its `Closes #<id>`
                              closes the ticket at merge (no closing keyword: `Ref:`,
                              and you close it). Several repos: only the last one's
                              MR/PR carries the closing line; merge it last
```

Full step-by-step: [08-ticket-pipeline.md](08-ticket-pipeline.md).

### Three things to notice while it runs

1. **Retrieval is offloaded.** The gatherer's expensive context is discarded. The planner
   only sees the brief.
2. **Model and effort are matched to the work, per dispatch.** Every dispatch carries a
   **tier** from a six-row ladder, and the tier sets both the model and the effort for that
   run. Pipeline roles start at a tier named once in the `dispatch-weight` skill; the plan
   sets each track's tier, and the user approves them at the gate. Only three mechanical
   agents pin a model (`haiku`, a family alias), and a pin is a minimum a tier can raise —
   see [Dispatch tiers](#dispatch-tiers-model-and-effort-from-one-ladder).
3. **Handoffs are files.** Inspect them under `…/handoffs/<TICKET>/` while it runs. They
   stay until you delete them.

---

## The flow catalogue

| Flow | What it does | Why it exists |
|---|---|---|
| **`/start-ticket`** | ticket id → reviewed single-commit branch (the flagship) | the default path for ~95% of tickets |
| **`/pitch`** *(solo)* | raw idea → a **verdict**: build, kill or park. Six questions in about an hour, two cold search subagents, and an anonymised `pitch-judge` | the furthest upstream thing here, because it runs before a repo exists. Stops ideas that should never reach a pipeline at all. [solo 02](../solo/02-the-kill-gate.md) |
| **`/charting`** | foggy effort → a **map** of tickets on the tracker, resolved one per session until nothing is left to decide. Generates the **dependency picture** on demand and after every ticket close | upstream of everything here: work too big for one session and too foggy to plan. Hands off to `/start-ticket` once the route is clear. **Both entrances run it.** [solo 03](../solo/03-charting.md) is stage 2 on a greenfield repo; run it directly on a codebase that already exists, which is also what [team 03](../team/03-massive-tickets.md) wraps its three commands around |
| **`/bootstrap`** *(solo)* | decided-but-empty repo → a **scaffolded one**, plus one report: seven checks, evidence per row, no classification | the only flow that runs **once per project**. It makes `/start-ticket`'s preconditions true — including the layer specialists, which it calls `/adapt-to-stack` to generate. [solo 04](../solo/04-the-bootstrap.md) |
| **`/cut-backlog`** *(solo)* | closed map + scaffolded repo → an ordered **backlog** of work units, approved on a board before anything is created, then the same **dependency picture** over the tickets that now exist | the last stage of the solo path, and where it stops. Units are cut from the **smallest version**, not from the map's decisions — one unit = one thing the app can now do. [solo 05](../solo/05-cutting.md) |
| **`/adopt`** *(solo)* | an existing project not built through the solo path → a **verdict** (build, kill or park) plus an **entry point**: Serena first, a cold `project-surveyor` survey, gate questions one at a time, and the same hard kills and anonymised `pitch-judge` as `/pitch` | a side door onto the path. Code that exists is evidence, not a reason to continue. A build enters at `/pitch`, charting or cutting, with the map seeded and setup done; it scaffolds nothing. [solo 09](../solo/09-adoption.md) |
| **`/add-feature`** *(solo)* | one feature for a product already past the seam → a **verdict** (build or kill, or rerouted to `/adopt`) plus a **route**: onto the open map, into one work ticket, or into a small map | the way back in from the far side of the seam. The burden of proof is on the feature, and a build is routed by fog, never by size. [solo 10](../solo/10-the-feature-gate.md) |
| **`/prototype`** | a design question nobody can settle on paper → **throwaway code built to be reacted to and then deleted**: one interactive harness for *does this logic hold up*, or several radically different takes on one screen for *what should this look like* | some decisions only get answered by looking at them run. It is the skill behind charting's `prototype` ticket type — and the reaction is the output, so an agent that builds three variants and picks one has answered nothing. [`templates/skills/prototype/`](../../templates/skills/prototype/SKILL.md) |
| **`/adapt-to-stack`** | a repo's `CLAUDE.md` → **one layer specialist, its slice-mode variant and one standards skill per layer**, in that repo's own `.claude/`, created and never overwritten, ending in one report | the chain is written down once and everything downstream is generated from it — copying it by hand is transcription, and transcription drifts. **Not a stage**: it runs wherever the layer files first get made real, and again every time the chain grows. [11](11-adapting-to-your-stack.md) |
| **decompose path** | large ticket → independent slices, built **one at a time** → one commit per repo | when a ticket is too big for one sequential pass. [09](09-decompose-path.md) |
| **`/start-massive`** *(team)* | a **foggy** ticket on an existing codebase → a local map of small tickets, then stops | `/charting` pointed at a mature multi-repo workspace instead of a greenfield repo. Use when you sit down to plan and cannot. [team 03](../team/03-massive-tickets.md) |
| **`/resume-massive`** *(team)* | walks that map — one ticket per session: claim, dispatch by type, gist, close, regenerate. Owns the three endings and the closing review sequence | a map runs for weeks; every session has to start from the map rather than from memory. [team 03](../team/03-massive-tickets.md) |
| **`/build-chart-ticket`** *(team)* | one `make:<layer>` ticket off a map → gatherer delta → planner → tier approval → the single layer specialist the label names → review of that ticket | the map already decomposed the work, so this deliberately has **no** track allocation and no slice fork. [team 03](../team/03-massive-tickets.md) |
| **`/fix-ticket`** | QA bounce-back → diagnose root cause → fix in place: **amend** an unpushed branch; add a new `fix(...)` commit to a pushed one in each QA round, on your yes; cut a new fix branch for a merged one | a returned ticket stays one ticket, and one commit per branch unless the branch was already pushed |
| **`/test-ticket`** | E2E **integration test** against staging, or against **local** where there is no staging tier — produce the real event, reconcile the resulting row/state, **and bank/reuse a per-scenario test recipe in memory** | proves it works where it will actually run *and* learns how to produce each scenario's events once, then reuses it |
| **`/resume-ticket`** | reopen an in-flight ticket across sessions; if it had **deferred decisions**, collect the now-available answers and re-enter in delta mode. It starts from one light status digest, and posts a closing comment, on your yes, when the work ends there | tickets span days; open questions get answered later; they wait in `open-questions.md` in the ticket's handoff folder |
| **`/close-ticket`** | finalize + update the ticket's `feature` memory | clean end-of-ticket bookkeeping |
| **`/end-of-day`** | **daily memory nomination**: harvest the day's durable conclusions, dedupe vs memory, approve each item individually | deliberate memory — nothing enters the knowledge base un-reviewed. [10](10-memory-hygiene.md) |
| **`/garden-memory`** | **periodic memory staleness report**: read-only check of stored memories' files and code symbols against main (the report says whether it covered them all, `coverage: full` or `partial`), a lint re-run and a near-duplicate sweep; changes apply row by row, each approved | catches memories that went stale; stops the memory decaying into a junk drawer. [10](10-memory-hygiene.md) |
| **`/confirm-deployment`** | **release gate** (not ticket-scoped): review a tag-to-tag delta across repos before a production deploy — code review + deploy-risk scan (migrations, queues, config/secrets) → GO/NO-GO | a last read-only safety net before prod |
| **`orchestrator-mode`** | **every flow loads it at its step 0**; outside a flow the session offers it once, when the work spans several steps, files or repos, and switches only on your yes. The session then dispatches instead of working: it keeps gates, small gate reads, memory reads and its own notes, and sends its own git changes to `@git-operator` (pipeline agents keep the git their charters give them), memory writes to `@memory-writer` and tracker writes to `@poster`. After each agent returns it runs `context-checkpoint`, at most once per step | the same tier ladder, approvals and no-silent-repeat rules in every flow, and for work no flow covers. Inside a flow, the flow's step 0 names its agents and inline steps; the mode supplies the tier, the brief, the approvals and the checks. [`templates/skills/orchestrator-mode/`](../../templates/skills/orchestrator-mode/SKILL.md) |
| **`check-code`** | the Serena pre-flight before a code dispatch — right project active (or the repo's own server on route C), memory status, an agent type that has the tools | **not a flow you type**: orchestrator mode loads it, so no code dispatch leaves without Serena. [`templates/skills/check-code/`](../../templates/skills/check-code/SKILL.md) |
| **`next-steps`** | the four-field block **every flow prints last**: what landed and where, what is yours because only you can do it, the literal next command with its **argument filled in**, and whether it runs in this session or a fresh one | **not a flow you type** — one definition that every terminal point invokes, the same argument as `dispatch-weight` below. A stage that finishes and says nothing leaves you holding it, and nothing in the output says so. [`templates/skills/next-steps/`](../../templates/skills/next-steps/SKILL.md) |

You don't need all of these. Start with `/start-ticket`. Add the others as the pain they
solve shows up.

**`(solo)` / `(team)` marks a flow only one entrance installs.** Unmarked means both. The
template READMEs carry the same split per file:
[commands](../../templates/commands/README.md), [agents](../../templates/agents/README.md),
[skills](../../templates/skills/README.md). They are the authority on what to copy.
Note `/charting` is deliberately unmarked while all three `*-massive` flows are team. The
skill is shared, but the flow wrapped around it is not.

**The dependency picture has no row of its own because it is not a flow.** It has no
command and no agents. It is a page ([`templates/views/`](../../templates/views/README.md))
that the flows above fill with data and open when asked, and that every ticket close on a
map rewrites without opening. A clicked ticket shows the command that starts it.

**`next-steps` is not a flow either and still gets a row**, on a different test: it is the
last thing **every** flow above does, so a reader of this table who does not meet it writes
an ending without one. The picture is optional and per-tracker; the block is neither.
`orchestrator-mode` and `check-code` get rows for the same reason: every flow runs inside the
mode, so a reader who skips them misses how every flow spends models.

---

## The standout feature: `/test-ticket` *learns*

The hardest part of an end-to-end test is working out **how to produce the event**
(which message / API call, in what order, for that specific scenario). The first time
`/test-ticket` tests a `(scenario × event)` combination, it traces that path once. It then
**banks it in memory as a reusable recipe**: the run only drafts it, and after the run, once
you approve the exact text, `@memory-writer` writes it. Every future test of that scenario
**reuses the banked recipe instead of re-deriving it**. A bug the run finds is posted on
the ticket as one comment, once you approve its text, through `@poster`; a clean pass posts
nothing.

To stop the recipe silently rotting, each recipe stores a **fingerprint** of the flow it
was derived from (e.g. the ordered acceptance-test steps). On every reuse the planner
re-pulls the source and diffs the fingerprint. If the process changed, the recipe is
marked stale and re-derived. Memory that self-checks.

This is the compounding loop (PHILOSOPHY §4) applied to **testing**. The second time you
E2E-test a scenario, the agent does not re-learn how to produce it. It pulls the recipe
it banked last time, checks nothing moved, and runs it.

---

## Deferred decisions (the grilling gate)

Real tickets have open questions that only a human (or a spec that doesn't exist yet)
can answer. Rather than block, the grilling gate lets you **defer**. A deferred question
is managed, not forgotten, so dependent work proceeds. `/resume-ticket` can pick it up
days later when the answer lands. What *managed* requires is owned by
[`templates/skills/grilling/`](../../templates/skills/grilling/SKILL.md). Where the gate
sits in the pipeline is [08-ticket-pipeline.md](08-ticket-pipeline.md).

---

## Dispatch tiers: model and effort from one ladder

An agent's frontmatter is a static property of its file. The difficulty of the work it is
about to be handed is not. This section is the dial between the two — two dials, really:
**model** decides which mind runs the dispatch, and **effort**, the second dial, decides how
hard that mind works before it answers. One **tier** sets both, from one row of a six-row
ladder kept in [`templates/skills/dispatch-weight/`](../../templates/skills/dispatch-weight/SKILL.md).

### Why pipeline position is the wrong thing to price on

- **An agent loop re-sends its accumulated context on every step.** A track's cost is
  therefore *steps x context size*, and the context grows as the steps accumulate. That is
  **superlinear in steps, not linear in tokens**. A model that is cheaper per token but
  takes several times more steps on a long task costs **more** per ticket, not less.
- **Upstream planning removes DISCOVERY steps from the implementer. It does not remove
  EDITING steps.** The gatherer and the planner hand over Serena-verified file/symbol
  targets, so the implementer stops hunting. It still has to hold several files consistent
  through a signature change, and **that** is where step count explodes. No amount of
  planning upstream makes that part cheaper.
- **Therefore: pipeline position does not decide the implementer's tier. Ticket shape
  does.** *"Implementers are mechanical, so implementers are cheap"* prices the **role**.
  The cost lives in the **ticket**.
- **But breadth and depth are different costs.** A wide change — many files, several
  callers — costs steps, and a mid-sized model at high effort handles steps well. A change
  that needs judgement — an unclear root cause, a design call — is where the strong model
  earns its price. So **breadth alone reaches at most `standard`** (sonnet at high effort),
  and only a **depth** reason buys an opus tier.

> **One measurement, and it is a snapshot rather than a recommendation.** As of **August
> 2026**, the [DeepSWE long-horizon benchmark](https://deepswe.datacurve.ai/) measured a
> cheaper-per-token model taking roughly **2.7x the steps** of a stronger one on multi-file
> repository tasks, and costing about **twice as much per task** as a result. Read it as an
> illustration of the mechanism above — steps, not token price, set the bill — and not as a
> standing verdict on any named model. It measured one model pair on multi-file tasks, not
> this ladder: under the ladder, breadth alone stays on sonnet at high effort, which is the
> setting that benchmark did not test. Re-measure before you rely on the ratio: every model
> in it will have moved.

### a. The tier is per dispatch, not per ticket

**This is the part most setups get wrong**, and it is worth doing before anything else:
**inventory every place your pipeline hands work to an implementation agent.** In a mature
pipeline it is five or six sites, and typically **only one of them has the plan in hand**.

**Run the inventory off the tool lists, not off the job titles.** The test is *can this agent
edit code* — grep your agent files for the edit verbs and see which ones come back. Reading
the names instead misses the agents that quietly write and amend (a cross-slice test writer
is an editing agent). No editing agent pins a model, so every one of them is tiered per
dispatch.

| # | Dispatch site | Has the plan? | Weighed by |
|---|---|---|---|
| 1 | the initial track dispatch, in chain order | **yes** | `@planner`, in the plan |
| 2 | the **drift fix** after the alignment gate (slices, or chain mode on one slice) — asks the user | no | `@aligner`, with its drift report |
| 3 | each slice on the decompose path ([09](09-decompose-path.md)) | yes, per slice | `@planner`, per slice |
| 4 | the **review-fix re-pass** after `REQUEST CHANGES` — asks the user | no | `@release-reviewer` as judge when it runs, from the per-repo `@repo-reviewer` proposals; the `@repo-reviewer` itself when the judge is skipped |
| 5 | the QA bounce-back (`/fix-ticket`) | no | `@fixer-planner`, in the fix plan |
| 6 | a secondary command that dispatches a specialist directly (`/build-chart-ticket`) — its own plan gate | its own | its own planner step |

The numbering is `/start-ticket`'s; every other copy follows it. A site whose track has no
specialist dispatches the
[fallback](../../templates/skills/dispatch-weight/SKILL.md) instead, under the same site
number and with the same tier.

**A tier field on the plan covers site 1, the initial dispatch, and silently misses the
rest.** Site 4, the
review re-pass, is the most expensive one to miss: it is where a track that has *just failed review* gets handed
back to the same model that failed it, on the reasoning that the ticket was classified
`light` an hour ago.

Whoever has just looked at the work does the weighing. **A flow's orchestrator never computes
one itself** — it reads the tier and routes, and the user approves it. That keeps the
judgement with the agent holding the evidence. Outside a flow there is no planner, and the
orchestrator-mode skill classifies the tier itself, by the same rule.

### b. One definition, many call sites

The classification rule lives in **one named unit** that every dispatch site invokes, flows
and orchestrator mode alike:
[`templates/skills/dispatch-weight/`](../../templates/skills/dispatch-weight/SKILL.md).

Six sites restating "more than N files means a higher tier" is six copies of a threshold. They
will not be six copies for long. Tune the criteria **in the skill**, and every site moves at
once — the same argument this repo already makes for generating layer specialists instead of
copying them ([11](11-adapting-to-your-stack.md)).

### c. The rule itself

Classify **the change about to be made** into a tier, with a **one-line reason naming the
criterion that fired**. The tier is the higher of two readings. **Breadth** — file count over
a threshold, more than one repo, a shared contract or signature with several callers — tops
out at `standard`. **Depth** — a placeholder seam left by a deferred decision
([the grilling gate](#deferred-decisions-the-grilling-gate)), an unclear root cause, a design
call — is what earns an opus tier. On a fix pass, a contract- or schema-tier finding is depth
(at least `heavy`), any finding saying the *design* was wrong is depth (`deep`, so it asks),
and several findings against one track is breadth. A borderline case goes to the higher
tier.

The reason line is what makes the thresholds auditable later, and
[the calibration loop below](#calibrating-it-and-the-trap-it-catches) reads those lines. A
tier nobody can audit drifts.

### d. Invariants, and what breaks without each

| Invariant | The rule | What happens without it |
|---|---|---|
| **Asymmetry** | Borderline goes to the higher tier. | The cheap direction wins ties — and its failures are the ones invisible in the output. |
| **No silent repeat** | Every repeat asks the user first, with why the pass failed and the proposed tier. A step up is one tier, for the agent at fault only; a fix the agent did not cause asks whether to keep its tier or scale down. | A loop that is not converging spends a strong model's budget in the dark, and the person paying finds out from the bill. |
| **Minimum** | A frontmatter pin is a minimum a tier may raise and never lower. | A per-dispatch heuristic silently overrules a decision made by somebody who knew the agent — once per dispatch, forever. |
| **Approval** | `trivial`, `light` and `standard` run without asking, and so does anything at or below a tier the plan gate approved or a role's starting tier. `deep`, `critical`, a step up, every repeat, anything above the approved tier, and `heavy` that no plan approved all ask first. There is no switch that turns asking off. | Cost becomes something that happens to the user instead of something they chose. |

The rule that a re-dispatch could never run below its previous tier is gone: a fix the agent
did not cause may run lower, but only after the user says so. And *"escalate one tier
whenever review sends it back"* is still not a substitute for re-classifying: a returned
ticket can be a one-line rename that needs nothing, so the proposal comes from what the
findings ask for, and the one-tier step up applies only to the agent at fault, after asking.

### e. The dispatch sets model and effort

**Every dispatch sets both `model` and `effort`, from one ladder row.** A value given at
dispatch time overrides the agent's frontmatter; an omitted one falls back to the
frontmatter, then to the session
([sub-agents doc](https://code.claude.com/docs/en/sub-agents)). So a dispatch that omits
either one hands that dial to whoever happens to be running the session. `low` is never used,
and `haiku` never runs below `high`.

> **The model is a family alias.** The dispatch `model` field takes `haiku`, `sonnet` or
> `opus`, which resolve to the newest version of that family. On other providers (Bedrock,
> Vertex and the like) an alias can resolve to an older one
> ([model config](https://code.claude.com/docs/en/model-config)) — know which yours does.
> The few agents that still pin a model pin a family alias too, as a minimum.

### Why not two versions of each agent

The obvious alternative is a cheap twin and a strong twin of every implementer. Take the
dispatch parameters instead.

**Model and effort are dispatch parameters, not part of an agent's identity.** Fork an agent
when its **behaviour** differs — a different branch, a different handoff path, different
commit rules. That is why `slice-layer-specialist` exists next to `layer-specialist`
([09](09-decompose-path.md)): slice mode changes where the agent works and what it commits,
not how clever it is. Never fork one because only its capability tier differs.

**The cost compounds, and this pipeline already forks for behaviour.** Two variants per role
become **four** the moment you add a tier axis to the slice axis, and every behaviour fix
then has to land in all four. That is transcription with a multiplier, and this repo already
refuses hand-copying for exactly that reason: *"Copying is transcription, and transcription
drifts"* ([11](11-adapting-to-your-stack.md)).

### Calibrating it, and the trap it catches

**Every dispatched track's handoff opens with one fixed line**, which the orchestrator
writes into the dispatch prompt and the agent copies as its first line:

`Dispatched: <model>/<effort> (tier: <tier> — <breadth|depth>: <criterion>; pass: initial|continue N|review-fix N|drift-fix N|fix N|re-plan N|spec-edit N|resume N|re-sweep N; ladder: v1)`

For example: `Dispatched: sonnet/high (tier: standard — breadth: touches 5 files in one repo; pass: initial; ladder: v1)`.

`ladder` names the ladder version in `dispatch-weight`. A changed row bumps it, so old and new handoffs stay apart. Before each dispatch the session also prints one notice line to you: `→ <agent> · <model>/<effort> · tier <tier> — <criterion> · pass <pass>`.

`review-fix N`, `drift-fix N` and `fix N` count the fix passes of that kind, and the first QA
fix is `fix 1`. Three values are for new input rather than a failed pass: `re-plan N` (the
planner revises its plan), `spec-edit N` (SPEC mode again, on your board edits) and
`resume N` (a resumed run sends another role again for what changed); the approval rule
applies as written, so a `heavy` re-plan asks. `re-sweep N`, a closing review run again after
its findings, is a repeat, so it asks.

A `continue N` pass is not a fix. Each dispatch covers **one area** — one piece of code plus
its own tests — and the planner splits a wider track into parts before the gate. An agent
that still runs out of room writes down what is left, and the rest goes to a fresh agent at
the same tier without asking. Many `continue` passes on one track mean the planner cut its
parts too wide.

Because it is one fixed shape, `grep -h '^Dispatched:'` across the handoff folders reads it
back across several tickets in one pass. The pass number is what turns the log into a
signal: it separates *classified standard and finished* from *classified standard three times
and still going*. Three readings, three different fixes:

- **Tracks dispatched on breadth tiers keep failing review** → the **thresholds are too
  loose**. Tighten the criteria in the skill until the tier predicts the failures.
- **Nearly every dispatch classifies on depth** → the model is not the problem. **The
  tickets are too big or too foggy**, and the fix belongs in the ticket-cutting stage — the
  decompose path ([09](09-decompose-path.md)) or `/cut-backlog`
  ([solo 05](../solo/05-cutting.md)) — not in the dispatch line.
- **Step-up asks keep being declined, or keep being approved** → a declined ask says the
  proposals run high; an approved one on every fix pass says the first-pass tiers run low.
  Either way, tune the skill, not the answer.

Worth saying plainly, because the second reading is the easy one to miss: **reaching for a
bigger model is the cheaper-looking way to hide a sizing problem.** It works, it never shows
up in a diff, and it bills you for the sizing problem once per ticket instead of once.

### Supervising background work, not just weighing it

Weighing happens once, at dispatch. It answers "what model does this need," not "is it
still running." Those are different questions, and the second one has no hook to answer it:
a `PreToolUse`/`PostToolUse` hook fires on an event, and there is no elapsed-time event —
the harness notifies you when a background agent finishes and never while it is silent, so
a stuck one and a working one read identically until someone looks. A state file checked on
the next tool call does not close the gap either, because it fails exactly in the case that
matters: an orchestrator idle on a silent agent makes no next tool call to check it against.

So the rule stays prose, stated once at its owner,
[`templates/commands/README.md`](../../templates/commands/README.md): **whoever spawned
background work owns checking on it — at each multiple of its stated expectation** — and
every dispatch site that fires background work names the duty rather than re-arguing it.
That includes the `research` dispatches in `/start-massive`, `/resume-massive`,
`/feeling-lucky`, `/pitch` and the `charting`/`grilling` skills — six sites, one owner.
Only the main session runs work in the background: a subagent waits in the foreground,
splits what will not fit under the tool's maximum, or saves its work to its handoff and
hands the run back with the exact command for the main session to run — the
[long-running-work rule](../../templates/claude-md/global.CLAUDE.md#long-running-work).
Being prose is a disclosed property of this guardrail, not an oversight: the assertions for
it prove the rule is written at every site, never that an agent actually looked.

---

## Hand-built flows vs dynamic workflows

A **dynamic workflow** is a different built-in mechanism. Claude writes a JavaScript
script for the task you describe, and a runtime executes it in the background. The script
fans work across subagents while your session stays responsive. Intermediate results live
in the script's variables, not the model's context.

The flows in this playbook are **hand-drawn topology**. You choose the agents, the order
and the handoffs, and every hook in `templates/hooks/` fires at each step. A dynamic
workflow is **generated topology**. You describe the goal and Claude writes the plan, so
the shape can differ run to run.

**Decide between them like this:**

- **Orchestrator mode** — every flow runs in it. Outside a flow, say *orchestrator mode* (or
  accept the offer) when you want the work dispatched rather than done in the session. It
  owns the checking, the tiers and the asks.
- **Hand-built flow** — the shape of the work is known and repeats, and you want the
  guardrail hooks enforced at each step. The ticket pipeline is the canonical case.
- **Dynamic workflow** — the shape depends on what's actually in the repo and the width
  isn't known up front: "audit every file under `<PATH>`," "port every module in `<DIR>`."
- **Neither** — the task is one change in one file. See
  [12-when-not-to-use.md](12-when-not-to-use.md).

**Verified constraints** (see the [workflows docs](https://code.claude.com/docs/en/workflows)):

- Requires Claude Code v2.1.154+. Available on all paid plans. On Pro, enable it via the
  "Dynamic workflows" row in `/config`. On by default for Max, Team and Enterprise, but an
  org can disable it via managed settings.
- Trigger with the keyword `ultracode` in your prompt, or plain phrasing like "use a
  workflow" / "run a workflow." (Before v2.1.160 the literal keyword was `workflow`;
  the plain phrasing has always worked, in both versions.)
- **The keyword is an opt-in only in a prompt you type yourself.** As of v2.1.210 it does
  **not** start a workflow from `claude -p`, a scheduled task, an SDK prompt not stamped
  as human input, or a webhook/PR comment relayed into the session. A flow cannot trigger
  one on your behalf.
- `/effort ultracode` makes Claude choose a workflow for every substantive task in the
  session. To start a session already in it, `claude --effort ultracode` — **v2.1.203+**.
- Runtime caps: 16 concurrent agents (fewer on low-core machines), 1000 agents total per
  run. These are hard caps.
- The "Dynamic workflow size" guideline needs **v2.1.202+**. Before that there was no
  guideline and the effective behaviour was `unrestricted`. Values map to agent counts —
  `small` <5, `medium` <15, `large` <50, `unrestricted` none. **As of v2.1.219 the default
  is `medium`**. Earlier versions still defaulted to `unrestricted`. It's advisory, not a
  cap, because a prompt calling for a different scale overrides it. Set it from any
  settings file with the `workflowSizeGuideline` key, the form worth templating. The
  `/config` row hides once one is set.
- A run that grows unusually large gets a **`Large workflow` warning** on its progress
  line — more than 25 agents scheduled, or a projected token total past 1.5M
  (**v2.1.203+**). It is advisory: it does not pause or cap the run. Choosing a size
  guideline replaces the 25-agent threshold with that guideline's count, and sessions with
  ultracode on never show it.
- **"No mid-run user input" is narrower than it sounds.** The *script* cannot ask you
  anything, and it has no direct filesystem or shell access. Agents do the reading,
  writing and running. But **agent permission prompts still interrupt**: a shell command,
  web fetch or MCP call outside your allowlist prompts you mid-run. Allowlist what the
  agents need *before* a long run, or it will stop and wait for you. For genuine sign-off
  between stages, run each stage as its own workflow.
- **The spawned subagents always run in `acceptEdits`, whatever the session's permission
  mode**, and inherit your tool allowlist. File edits are auto-approved inside a run. Know
  that before you point one at a repo you care about.
- Monitor a run with `/workflows`. Press `s` on a finished run to save its script as a
  command, to `.claude/workflows/` (project, shared) or `~/.claude/workflows/` (personal).
- Resume only works within the same session. Exiting Claude Code restarts the workflow
  next session.
- `/deep-research` is the bundled workflow, and the cheapest way to see the machinery
  before writing your own. Since v2.1.218 it only runs when you invoke it.

### Where the guardrails stop

Agents spawned inside a workflow always run in `acceptEdits` mode, whatever the session's
own permission mode is. They inherit the session's tool allowlist, and file edits are
auto-approved. The hooks in `templates/hooks/` are **not** a step-level gate inside a
workflow, and there is no mid-run intervention once it starts.

What actually remains under your control:
- **Scope the run narrowly** — a broad goal is a broad blast radius, since nothing checks
  each step as it happens.
- **Set the tool allowlist before starting** — it's inherited, not renegotiated per agent.
- **Pin `workflowSizeGuideline` in settings** — a stable, reviewable default beats
  relying on whatever the model infers per prompt.
- **Read the plan at the approval prompt** — that's the one checkpoint before the script
  runs unattended.

---
> **Last verified against:** Claude Code `2.1.353` — December 2026 (dispatch-time `model`
> takes a family alias, and dispatch-time `model` and `effort` both override the frontmatter)
