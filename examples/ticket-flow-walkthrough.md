# Example — a `/start-ticket` run, narrated

A generic, sanitized walkthrough, so you can picture the flow before you build it. The
ticket, the stack and the names are invented. Substitute your own. Assume a three-layer
chain: data model → backend API → frontend.

---

**You type:**
```
/start-ticket PROJ-482
```
> PROJ-482: "Users can set a display timezone; times in the activity feed render in it."

---

### 1. `@ticket-analyzer`
Reads PROJ-482, writes `handoffs/PROJ-482/ticket-analyzer.md`:
- **Goal:** per-user timezone preference, applied to activity-feed timestamps.
- **Acceptance criteria:** [ ] preference persists · [ ] feed renders in it · [ ] default = account region.
- **Topic terms for the gatherer:** `User`, `ActivityFeed`, timestamp formatting, user-preferences.
- **Open questions:** what's the default when the region is unknown?

### 2. `@context-gatherer` (throwaway context)
- **Memory query** → finds a prior memory: *"timestamp rendering was centralized into
  `formatFeedTime()` last quarter; don't format in components."*
- **Code-nav** → `find_symbol formatFeedTime`, `find_referencing_symbols` → 6 call sites,
  all in the feed. `User` model has no `timezone` column yet.
- Writes `context-gatherer.md`: blast radius = the `User` table, the prefs API, and
  `formatFeedTime`. Flag: *don't reintroduce per-component formatting.*

### 3. `@planner`
Reads both briefs, does a pinpoint read of `formatFeedTime`, writes `planner.md`:
- **slice-count: 1** (small, sequential).
- **Steps:** add `timezone` to `User` (migration) → expose it on the prefs API + thread it
  into `formatFeedTime` → add a settings control + pass the value through.
- **Track allocation** (initial dispatch only), in chain order:
  - data-model specialist — tier: light (sonnet/medium) — breadth: one nullable column,
    nothing reads it yet
  - backend specialist — tier: standard (sonnet/high) — breadth: `formatFeedTime` signature
    changes, 6 callers; no depth reason, so breadth tops out here
  - frontend specialist — tier: light (sonnet/medium) — breadth: one settings control,
    passes an existing value through
- **Tier request:** the three tiers above; reviewer tier `standard`; `final review: skip —
  one repo, and the signature change stays backward-compatible inside it`.
- **Open question for grilling:** default when region unknown?
- **Final commit message:** `feat(profile): per-user display timezone for activity feed [PROJ-482]`
- Cuts the branch `PROJ-482_display-timezone` (fetch → main → pull --rebase → branch).

### 3b. Grilling gate
The planner surfaced one open question, so the gate is one question long. It still opens
with what is being decided, in the `grilling` skill's shape:

> **We are deciding one thing: what timezone the feed uses before we know where the user is.**
> There is 1 question.
>
> ❓ **Q1 of 1** — **Fallback timezone**: what do we show when the user's region is unknown?
>
> UTC — same for everyone, and obviously "not personalised" when someone spots it.
> The server's local zone — right for most users today, wrong and invisible for the rest.
>
> ➡️ UTC, because a wrong-but-plausible time is harder to notice than a neutral one.

You answer UTC. It is cheap to reverse: one default in one function, so no deferral is needed.

The same gate shows the tiers and the final-review proposal. You approve them as they stand,
and the orchestrator writes them into `planner.md` as `approved tier:` lines and
`approved final review: skip`.

### 4. Layer specialists, in order
- **data-model specialist:** adds the `timezone` column via a migration. The handoff records
  *"column `timezone` (string, IANA name, nullable, default NULL → treat as UTC)."*
  Amends → 1 commit. Tests green.
- **backend specialist:** reads that contract, exposes `timezone` on the prefs endpoint, and
  threads it into `formatFeedTime(ts, tz)`. The handoff records the API field name. Amends.
  Its handoff opens with the line the orchestrator put in its prompt:
  `Dispatched: sonnet/high (tier: standard — breadth: formatFeedTime signature changes, 6 callers; pass: initial; ladder: v1)`.
- **frontend specialist:** adds the settings dropdown, then passes the saved value through.
  Amends.
- **`@aligner`, chain mode** (3 layers touched): reads `planner.md` and the three layer
  handoffs against the one branch. Column `timezone` ↔ API field `timezone` ↔ UI binding all
  agree, so `aligner.md` says `ALIGNED`. ✅

### 5–6. Review
- `@repo-reviewer` (one repo, so one reviewer), at the reviewer tier `standard` — the highest
  tier any track ran at, read from each handoff's `Dispatched:` line. Its prompt says
  `final: yes`, because the gate skipped the judge. All ACs met, tests pass, branch is 1
  commit, convention OK. Drafts the PR description, ending in the closing line (step 7).
  FINAL verdict: APPROVE. Proposed re-pass
  tiers: none — that section is filled only on `REQUEST CHANGES`. Had a missed
  `formatFeedTime` caller sent the backend back, it would propose
  `backend specialist — tier: standard (sonnet/high) — breadth: <criterion> — cause: agent — needs-user: yes`,
  and the session would ask you before the re-pass (`pass: review-fix 1`) — one tier up for
  the agent at fault
  would be `heavy`, and that step up is yours to approve.
- The judge was skipped, so the session writes `repo-reviewer.md` as a copy of the one
  per-repo verdict.
- Final verdict: APPROVE.

### 7. Land
- The orchestrator drafts from the handoffs. Zero `gotcha` memories: the one trap, formatting
  in components, is already in memory. Then one `feature` memory: *"Per-user timezone lives
  on `User.timezone` (IANA, null=UTC); feed formatting stays centralized in
  `formatFeedTime(ts, tz)`; default unknown-region = UTC (decided PROJ-482)."* You approve the text and
  `@memory-writer` writes it.
- One closing comment for the ticket: what shipped, the branch and its head sha. You approve
  the exact text and `@poster` posts it. The comment never closes the ticket.
- The PR description ends with the tracker's closing line. On GitHub that is `Closes #<id>`,
  and merging the PR closes the ticket. A tracker with no closing keyword gets
  `Ref: PROJ-482` instead, and you close the ticket yourself.
- Handoff files stay on disk as scratch space until you delete them.
- `@git-operator` pushes the branch, because this repo is allowlisted: the session's own git
  goes to it, while the planner and the specialists ran theirs under their own charters.
  **You** open the PR.

---

### What to notice
- The memory hit in step 2 stopped a whole class of mistake (formatting in components)
  before design even started.
- The planner never touched code or memory. The reviewers never touched code.
- The branch is one commit. Besides the code, the durable artifacts are one `feature` memory and one closing comment on the
  ticket, and the memory will answer the *next* timezone question in one query.
