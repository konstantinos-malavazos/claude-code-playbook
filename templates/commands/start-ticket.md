---
description: Run the full ticket pipeline for a tracker id → a reviewed, single-commit branch.
argument-hint: <TICKET-ID>
---

You are the **orchestrator** of the ticket pipeline for `$ARGUMENTS`. You dispatch scoped
agents in order, each reading/writing handoff files under
`<workspace>/.claude/handoffs/$ARGUMENTS/`. You do not implement or review yourself. You
route, gate, and consolidate.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: creating the handoffs folder, the ledger row, the grilling and tier gate, the slice-board gate, the memory-batch gate, the poster-batch gate, the `approved tier:` lines and `open-questions.md`, the skip-path `repo-reviewer.md`, the route C server start, the read-only `git diff --stat` tier re-check and head sha reads, the checkpoint lines.
Dispatched in this flow: code questions → @serena-lookup, the spec and slice board → @planner in SPEC mode, the alignment check → @aligner (in chain mode on a one-slice ticket with two or more layers), the Land memory draft → general-purpose (read-only), the session's own git changes → @git-operator (pipeline agents keep the git their charters give them), memory writes → @memory-writer, the closing comment → @poster. Anything not listed inline is a dispatch.

## Preconditions
- Register the ticket for metrics if you use the ledger (docs/team/01).
- Create the handoffs dir for `$ARGUMENTS`.

## The dispatch rule — applies at EVERY dispatch below

Every dispatch this flow makes — pipeline agents and implementation specialists alike —
carries a **tier**, and you set model and effort from that tier's one ladder row on every
dispatch call, as the `dispatch-weight` skill defines it; never `low`, and never omit either
one. **You never classify an implementation dispatch yourself** — the agent holding the
evidence does, the user approves it at the gate, and you read the answer and route:

- **Pre-plan dispatches** (the analyzer, the gatherers, the planner) run at their starting
  tiers from `dispatch-weight`, without asking, unless one is `deep` or `critical`.
- **Approved tiers.** The plan's tiers are approved once, at the grilling gate (step 4), and
  recorded in `planner.md` as `approved tier:` lines. Dispatch on them. `deep`, `critical`,
  and any dispatch above its approved tier ask the user first.
- **No silent repeat.** Every repeat — a red or incomplete pass, a re-pass, a drift fix, an
  integration-tester route-back — asks the user first, showing why the pass failed and the
  proposed tier. A step up is one tier, for the agent at fault only. On a fix the agent did
  not cause, say why it now looks lower and ask: keep the previous tier or scale down.
- **A pin is a minimum**, per the `dispatch-weight` skill's invariant 3: a model-only pin
  lifts the model, and effort then comes from that model's row.
- **Serena paragraph:** paste the `## Dispatch paragraph` of the `code-access` skill, with its
  `<live tools>` slot filled, into every dispatch of an agent that reads or changes code: the
  gatherers, the planner, the specialists and their fallbacks, `@aligner`,
  `@integration-tester` and the reviewers. A re-dispatch carries it too: a review fix, a drift
  fix, an `@integration-tester` route-back, an alignment return. The analyzer, SPEC mode,
  `@integrator`, the drafter and the three writers read no code: none of those gets it.
- **No specialist for the track** → follow the `## No specialist — the fallback dispatch`
  section of the `dispatch-weight` skill, at any of the sites below, slices included. A
  specialist that exists always wins.

- **Dispatched line:** write this line into every dispatch prompt, and tell the agent to copy
  it verbatim as its handoff's **first line**:

  `Dispatched: <model>/<effort> (tier: <tier> — <breadth|depth>: <criterion>; pass: initial|continue N|review-fix N|drift-fix N|fix N|re-plan N|spec-edit N|resume N|re-sweep N; ladder: v1)`

  `<model>` is the family alias you set on that dispatch and `<effort>` the effort of the
  same row. `ladder` is the version line under *The ladder* in the `dispatch-weight` skill. `<criterion>` is the one the `dispatch-weight` skill named. `N` counts that
  track's passes of that kind from 1. In this flow `re-plan N` is the planner revising its
  plan (step 4), `spec-edit N` is SPEC mode run again on a board edit (step 5), and `fix N` is
  the fix after an `@integration-tester` route-back; the `dispatch-weight` skill defines the
  others. Never an exact model id. A `continue N` pass sends the
  rest of a part whose agent ran out of room to a fresh agent at the same tier, without
  asking — the `dispatch-weight` skill's *One dispatch, one area* rule.

There are six implementation dispatch sites, and this list is their numbering everywhere
else:

- site 1 — **initial** dispatch of a track, on the approved tier in `planner.md` (step 5).
- site 2 — **drift** fix `@aligner` routes back (step 5) — an ask-the-user site.
- site 3 — each **slice**'s specialists on the decompose path (step 5).
- site 4 — the review **re-pass** on `REQUEST CHANGES` (step 6) — an ask-the-user site.
- site 5 — the QA **bounce-back** `/fix-ticket` dispatches.
- site 6 — the **secondary** command `/build-chart-ticket` dispatches.

The **pipeline dispatches** — the analyzer, the gatherers, the planner, the aligner, the
integrator, the integration tester, the reviewers, the SPEC-mode planner, the Land drafter,
`@memory-writer`, `@git-operator` and `@poster` — carry a tier and a `Dispatched:` line
too. The approved tiers cover sites 1 and 3; anything above them, and any `deep` or
`critical` dispatch, asks. The last three start at `light`, and that starting tier counts as
approved.

## Sequence
1. **@ticket-analyzer** — tier `trivial` (its pin) — tracker → `ticket-analyzer.md`.
2. **Gather** — on route C, start the servers for every `## Likely repos` key first with
   `bash ~/.claude/serena/serena-up.sh <key...>` (session plumbing — the `check-code` skill,
   route C), and again for the repos of any second round. Then fork on the rows of `ticket-analyzer.md`'s `## Likely repos`:
   - **one row** → **@context-gatherer** — tier `standard` — large memory + Serena sweep →
     `context-gatherer.md`.
   - **two or more** → one **@repo-gatherer** per row (tier `trivial`, its pin), **all in
     one message**, each →
     `repo-gatherers/<key>.md`. Then **@context-gatherer** in **stitch mode** →
     `context-gatherer.md` (tier `standard`). If it lists `## Missing repo coverage`, run
     **one** more `@repo-gatherer` round for those repos and stitch again — a bounded,
     planned round, not a repeat. Never a third round: what is
     still missing stays `[UNVERIFIED]` in the brief, and the planner raises it.

   Either way, if the brief's `## Stale memories` section is not `none`, relay its warning
   line to the user verbatim and carry on; a stale memory does not stop the flow.
3. **@planner** — tier `heavy` — design + track allocation with a tier per track +
   slice-count + final commit message + `final review: run | skip`; creates the branch →
   `planner.md`.
4. **Grilling gate — the tier gate** — load the `grilling` skill; present ONLY the
   planner's open questions to the user, plus its `## Testing seams` for them to confirm — the
   specialists test only at confirmed seams — and its `## Tier request`: each track's tier
   with its criterion, the reviewer tier, and the `final review` proposal. Call out any
   `deep` or `critical` tier; it needs an explicit yes. Write the answers into `planner.md`
   as `approved tier:` lines and one `approved final review: run | skip` line. Where
   `ticket-analyzer.md` says `chart make: yes`, add that line to `planner.md` too: its MR/PR
   takes `Ref:`, so where steps 7 and 8 say the merge closes the ticket, say instead that
   `/charting` on this ticket records and closes it. Collect
   answers or managed deferrals. If answers change the design, send @planner back to
   RE-PLAN (`pass: re-plan N`; it is `heavy`, so ask first). Its brief says the feature branch
   exists, so it cuts none. Re-present only the tiers that changed. Record deferrals in
   `<workspace>/.claude/handoffs/$ARGUMENTS/open-questions.md`.
   Once the plan is approved, run the `context-checkpoint` skill with `gate: plan-approval`.
5. **Decompose fork:**
   - `slice-count == 1` → dispatch the **layer specialists in chain order** (per the
     layer chain in the repo's CLAUDE.md). **Dispatch site 1**, the initial dispatch — apply
     the dispatch rule above, reading each track's `approved tier:` from `planner.md`. After
     each, confirm its build/tests are green and its handoff is written. A red or incomplete
     pass stops: ask the user, and step that agent up one tier only with their consent. If ≥2
     layers touched, dispatch **@aligner** with `mode: chain` (tier `standard`) before review:
     the **alignment** check of the layers' handoffs against the one branch, written to
     `aligner.md`. `ALIGNED` → review. `DRIFT FOUND` → **dispatch site 2**: any drift fix
     `@aligner` routes back is a proposal — ask first, naming the fix and the re-check,
     dispatch on the tier `@aligner` classified, not on the track's original one, then run
     `@aligner` again. `HALTED` → stop and tell the user. With one layer there is no check.
   - `slice-count > 1` → dispatch **@planner** with `mode: SPEC` (tier `heavy`, its starting
     tier). It runs `to-spec` and `to-tickets` and returns the board's path. If it writes no
     board and says there is only one slice, run the `slice-count == 1` bullet above instead,
     on the approved tiers. Otherwise show the user the board, and only the board. An edit
     sends it back with the edit (`pass: spec-edit N`; it is `heavy`, so ask first).
     Once the user approves the board, run the slices **one at a time, in the main checkout,
     in board order** (wave 1 first, then by slice number). A parked card has no work-unit:
     skip it. Per slice, per repo it touches: dispatch **@git-operator** (tier `light`, the
     repo path, expected starting branch `<base>`, handoff folder `handoffs/$ARGUMENTS/`) with
     `git -C <repo> checkout -b <TICKET-ID>_<slug>-slice-<N> <base>`, where `<base>` is that
     repo's previous slice branch, or the final branch for the first slice. It checks that the
     tree is clean and stops if it is not. Then dispatch its specialists in chain order — **dispatch site 3**, each slice on its own tier from the slice board.
     Each specialist's prompt carries the slice number, the tier, and per repo the path and the
     expected branch; a drift fix names the chain tip (the last slice branch) as that branch.
     @planner classified each slice's tier (one per layer where they differ), and approving the
     board approves those tiers; call out any `deep` or `critical` one, which needs an explicit
     yes. Start the next slice only after the previous one's last specialist returns. Then
     @aligner → @integrator → @integration-tester (see docs/shared/09). @aligner's drift fixes
     are site 2 above, and land on the chain tip. An `@integration-tester` route-back is a
     repeat too: ask before re-dispatching the slice it names, for the agent at fault only.
     The tester has parked its tests in the handoff folder, so the tree is clean; where it
     reported other dirt instead, show the user that report and stop.
     The ask names the whole round. On a yes, @git-operator cuts a fresh
     `<TICKET-ID>_<slug>-slice-<N>` from the final branch (expected starting branch: the final
     branch). Then that slice's specialists fix on the new branch, each given the parked path
     as its red test and told to leave no copy of it in the repo, and
     @aligner → @integrator → @integration-tester run again.
   - After the alignment check (or the last specialist, where there is none), run the `context-checkpoint` skill with `gate: alignment`.
6. **Review** — you dispatch every reviewer; no agent dispatches another.
   Review always runs. Its tier is the reviewer tier defined in the `dispatch-weight` skill,
   approved at the gate; re-check it first from `git -C <repo> diff --stat origin/<main>...HEAD`
   alone (which files and repos changed, never the diff text), and if that raises it above the
   approved tier, ask.
   1. One **@repo-reviewer** per repo the branch touched, **all in one message**, each →
      `repo-reviewers/<repo>.md`: that repo's verdict, its MR/PR description, and a proposed
      re-pass tier per track. A single-repo ticket is the same path with one reviewer. When
      `planner.md` says `approved final review: skip`, put `final: yes` in each prompt.
   2. Then, **only when `approved final review: run`**, **@release-reviewer** in ticket mode,
      the cross-repo **judge** → the consolidated `repo-reviewer.md`: the FINAL verdict, every
      finding tagged `[<repo>/<track>]`, and one re-pass tier line per specialist. On
      `skip`, **you** are the single writer of `repo-reviewer.md`: one repo → a copy of its
      `repo-reviewers/<repo>.md`; several repos → their concatenation, with the worst verdict
      as the verdict. Step 8 reads `repo-reviewer.md` either way.
   3. Once the verdict is in, run the `context-checkpoint` skill with `gate: review-verdict`.
   - `BLOCKED` → a reviewer halted, or a deferred decision for that repo is still open.
     **Stop and tell the user** which repo and why. Do not re-dispatch.
   - `REQUEST CHANGES` → **no automatic re-dispatch.** Show the user the verdict's proposed
     re-pass tiers and causes, then ask, per specialist — **dispatch site 4, the re-pass, and
     the one most setups miss:**
     - at fault (`cause: agent`) → ask to step that agent up one tier above its previous
       tier;
     - not at fault (`cause: not-agent`) → ask, saying why the fix looks lower: keep the
       previous tier or scale down.
     The proposal still comes from what the findings ask for, not a blanket one-tier bump —
     a one-line rename and a broken contract with three untouched callers both come back as
     `REQUEST CHANGES`; the step-up the rule allows is at most one tier, for the agent at
     fault, after asking. Then back to the responsible specialist (amend, don't add
     commits), and the re-review is mandatory, at its own reviewer tier. Before each
     re-pass, run the `context-checkpoint` skill with `gate: review-fix`, and put the ask
     there.
   - `APPROVE` → continue.
7. **Land** — the memories come from the handoff text only; nobody re-reads code for
   them. With no memory server installed, skip 1-3 and say `memory skipped: no memory server`.
   1. **Draft.** Dispatch one `general-purpose` drafter, tier `standard`. Limits: read-only;
      write only `<workspace>/.claude/handoffs/$ARGUMENTS/memory-batch.md`. Its brief carries
      these rules. **Visited code** = the files cited in the handoffs, minus the ticket's own
      diff. From what the handoffs say about that code, keep only traps, non-obvious whys,
      negative results, cross-repo contracts and per-config divergences; zero gotchas is
      normal. At most five `gotcha` entries: importance 8, `source_files` = the visited
      file, owner = that file's repo, each with its own `key:` (`g1`, `g2`, …). If more
      qualify, keep the five whose visited file the most handoffs cite, and list the rest as
      "not written". Then one `feature` entry (root cause / design / blast radius):
      `source_files` = the diff, importance 6, one owner project, with `links:` naming each
      gotcha's key. The file is in @memory-writer's input format, and every entry carries the
      full field set its `## Input` lists. In a multi-repo workspace each entry also carries
      `source_repo`: the folder name, under the workspace, of its owner's repo.
   2. **Gate.** Show the user each entry's exact text. They approve, edit or veto each one.
      Write their edits into `memory-batch.md`; delete a vetoed entry from it, and its key
      from `links:`. Once they have said yes to the exact text, add the line
      `approved: yes — <who/when>` to the file. No yes → nothing written.
   3. **Write.** Dispatch `@memory-writer` (tier `light`) with the file's path and
      `handoffs/$ARGUMENTS/` as its handoff folder. It writes the entries word for word and
      returns their ids.
   4. **Push.** Tell the user the branch is ready, then dispatch `@git-operator` once per repo
      (tier `light`, the repo path, expected starting branch the feature branch, handoff folder
      `handoffs/$ARGUMENTS/`) with `git -C <repo> push -u origin <branch>`. The push hook
      decides; a `blocked` is the unpushed case in step 8. **They** open the MR/PR.
   5. **Closing comment.** Draft one `comment` item for the ticket into
      `handoffs/$ARGUMENTS/poster-batch.md`: what shipped, the branch and head sha per repo.
      On a local-markdown tracker the item names the ticket's file path.
      Show the exact text; on yes, add the line `approved: yes — <who/when>` to the file and
      dispatch `@poster` (tier `light`) with that file and `handoffs/$ARGUMENTS/` as its
      handoff folder. No yes → nothing posted. The comment never closes the ticket. Where the
      tracker has a closing line (GitHub today), the merge of the MR/PR carrying it does;
      elsewhere the ticket stays open, and the hand-back tells the user to close it.
      The batch holds that one comment and never a `close` item.
8. **Say what they do now** — end with the `next-steps` block. On APPROVE: the branch, its
   single sha and the memory ids `@memory-writer` returned, plus
   any gotchas "not written". A vetoed gotcha was never written. Then the MR/PR
   description for each repo, from the consolidated `repo-reviewer.md`, which is theirs to
   paste with its closing line kept. Where the tracker has a closing line (GitHub today,
   `Closes #<id>`), the merge is what closes the ticket; elsewhere the ticket stays open, so
   tell them to close it. Then `/test-ticket $ARGUMENTS` where the ticket needs proving against a
   real environment, otherwise the next ticket — in a **fresh** session, because a ticket is
   sized to one context. **Where the allowlist did not permit the push**, say plainly that
   the branch is local and unpushed, and give them the one line to add to
   `~/.claude/repo-allowlist`. Never say merge.

## Guardrails
- Never write to the tracker, except the one closing comment of Land step 5, which
  `@poster` posts word for word after the user approves its exact text. This flow never
  closes a ticket. **`@git-operator` pushes the branch when `~/.claude/repo-allowlist`
  permits it, and not otherwise.** The hook is the authority. **Never push to the trunk, and never merge**: that is the step that
  makes a change the trunk's problem, and it stays yours. **Commit no AI-infra files**: `.claude/` (except `agents/` and `skills/`, which
  are product files generated from this repo's `CLAUDE.md`), MCP state, memory files.
- Keep the branch at exactly one commit per repo.
- The session runs no git change, writes no memory and posts nothing to the tracker:
  `@git-operator`, `@memory-writer` and `@poster` do, with the exact commands or the
  approved text.
- Never repeat a dispatch silently, and never dispatch above its approved tier without
  asking.
- Handoff files are ephemeral; only the Land memories (the gotchas and the feature memory)
  are durable. No in-flight state goes to memory.
