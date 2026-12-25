# 09 — The decompose path (large tickets)

Most tickets (~95%) run the sequential chain and produce one commit per repo. Some tickets
are genuinely large: one change rolled out across many independent units, or several
loosely-coupled features under one id. Split those into **independent vertical slices** and
build the slices **one at a time**, each on its own branch.

This is a *fork inside* `/start-ticket`, not a separate command. The planner proposes it
by setting **slice-count > 1**. You confirm it.

**This path assumes you can already name the slices.** Sometimes you sit down to plan and
cannot: the destination is clear but the route is not. Slicing is the wrong tool then,
because there is nothing yet to slice. That ticket gets **charted** first, with
[`/charting`](../../templates/skills/charting/SKILL.md). On a team, three commands wrap that
charting for an effort spanning repos: [../team/03-massive-tickets.md](../team/03-massive-tickets.md).
Solo, you run the skill directly and hand each make back to `/start-ticket`. Either way the
discriminator against this page is **fog, not size** — both say "large ticket" and they solve
different problems.

---

## Shape

```
@planner (slice-count > 1)
        │
@planner SPEC      runs to-spec: restate the plan as a slice-ready spec: name the testing seams
        │          and the behaviour boundaries to slice along
@planner SPEC      then to-tickets: split into independent vertical slices; render a SLICE BOARD
        │          (dependency waves + a DAG + each slice's tier) → YOU approve
        │          or edit; approving the board approves the slice tiers
        │
   sequential slices   each slice = a thin COMPLETE path through the layers it needs
   (main checkout)     (layer-1 → layer-2 → …), built by @slice-* agents one slice at a
        │              time, each on its own branch <TICKET-ID>_<slug>-slice-<N>, cut
        │              from the previous slice's — each dispatched on its own tier
        │
@aligner          cross-slice drift gate (read-only): do the slices agree on shared
        │          names/types/contracts/signatures? comments only — and it tiers
        │          any drift fix it proposes; the step up is asked, never automatic
@integrator       for each repo, fast-forward the single final branch to the last
        │          slice branch, then collapse to ONE commit per repo
@integration-tester   tests the COMBINED behaviour no single slice proves alone;
        │              folds its tests into each repo's one commit
        │
        └──► rejoin the normal path at @repo-reviewer → @release-reviewer
```

The two steps that produce the board ship as skills:
[`to-spec`](../../templates/skills/to-spec/SKILL.md) and
[`to-tickets`](../../templates/skills/to-tickets/SKILL.md). `/start-ticket` dispatches `@planner` in SPEC mode, which
runs both, so neither sets `disable-model-invocation` — the field would stop the path at the dispatch.

Every agent named above ships as a template:
[`slice-layer-specialist`](../../templates/agents/slice-layer-specialist.md) (generated one
per layer of your chain by [`/adapt-to-stack`](11-adapting-to-your-stack.md), whether or not
you ever decompose), [`aligner`](../../templates/agents/aligner.md),
[`integrator`](../../templates/agents/integrator.md) and
[`integration-tester`](../../templates/agents/integration-tester.md). The installer adds the
other three with `/start-ticket`, which names them. `@aligner` also runs on the sequential
path, in chain mode, when two or more layers were touched.

---

## Why vertical slices, not horizontal layers

A **vertical** slice is a thin end-to-end path (a little schema + a little service + a
little client) that is **independently verifiable**. A **horizontal** split (all schema,
then all service) forces a barrier between phases, and nothing can be tested until the
end. Vertical slices can be built and validated independently, and integrated incrementally.

---

## Why one at a time

The slices run one after another, in the main checkout. Each slice still gets its own
context, its own review and the alignment gate. Only the parallelism is gone.

Slices do not use git worktrees: Serena treats a worktree as a separate, unindexed project, and one Serena server has one active project, so parallel slices would race on it.

How a run goes:

1. **Order.** Slices run in the slice board's order: wave 1 first, then by slice number.
   The board's waves follow its dependency graph, so a slice never runs before a slice it
   depends on.
2. **One branch per slice.** For each slice, and each repo it touches, the session has
   `@git-operator` check out `<TICKET-ID>_<slug>-slice-<N>`. That cuts the branch from the repo's previous
   slice branch, or from the final branch `<TICKET-ID>_<slug>` for the first slice in that
   repo. It checks that `git status` is clean, then dispatches the slice's specialists in
   chain order. A slice layer with no slice specialist gets the
   [fallback dispatch](../../templates/skills/dispatch-weight/SKILL.md) instead, carrying the
   slice overrides and the slice's tier, with model and effort set from its ladder row. They commit on that branch. Each specialist checks that the expected branch
   is checked out before its first write, and stops if it is not.
3. **Strictly in turn.** The next slice starts only after the previous slice's last
   specialist has returned.
4. **The aligner reads the tip.** The last slice branch holds every slice, so Serena reads
   it as it is. `git diff` tells the aligner which slice made which change.
5. **The integrator collapses the chain.** Per repo, it fast-forwards the final branch to the
   last slice branch, collapses that to one commit, and deletes the slice branches.

**Fixes.** Every fix is asked first. A drift fix from `@aligner` carries its own tier, with
model and effort from its ladder row, and commits on the chain tip in that repo. A fix after the
integration tests goes on a fresh slice branch cut from the final branch, and then back
through `@aligner` and `@integrator`. So that the tree is clean for that branch, the
integration tester first parks its tests in the ticket's handoff folder, and puts them back
when it runs again. Later slices are never rebased.

---

## The invariants that survive decomposition

- **One commit per repo** still holds. The integrator collapses each repo's slice
  commits into one, using the planner's final commit message.
- **Cross-slice consistency** is a gate (`@aligner`), not a hope. It diffs the shared field
  names, types, and contract members across slices before integration.
- **Combined acceptance criteria** get their own tests (`@integration-tester`) because a
  behaviour that emerges from two slices together isn't covered by either slice alone.
- **Every dispatch is tiered on its own**, this path's two included: each slice at its
  initial dispatch, and the **drift fix** after `@aligner` reports that slices disagree. The
  drift fix is the site to watch here — nothing upstream planned it, so there is no plan to
  inherit a tier from, and *"the slices disagree about a shared contract"* is a depth reason.
  The rule is the `dispatch-weight` skill
  ([`../../templates/skills/dispatch-weight/`](../../templates/skills/dispatch-weight/SKILL.md)),
  the same one the sequential path runs; the reasoning is
  [07](07-the-flows.md#dispatch-tiers-model-and-effort-from-one-ladder). `@aligner`
  tiers the drift fix it routes, and the session asks before dispatching it.
  **`@integrator` and `@integration-tester` are tiered like any other dispatch** — both
  edit: the integrator collapses commits, and the integration tester writes cross-slice tests
  and amends them into each repo's commit. Neither pins a model any more, so each dispatch
  sets both dials from its tier's row.

---

## When to reach for it

Reach for decompose when a ticket is too big for one sequential pass **and** it splits
cleanly into independent paths (the classic case: the same change applied across N
independent units). If the parts are tightly coupled, the sequential chain is simpler and
safer. Don't decompose for its own sake.
---
> **Last verified against:** Claude Code `2.1.226` — August 2026
