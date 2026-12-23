---
name: commit-conventions
description: >-
  Canonical commit / branch convention for this workspace. Type/scope/ticket-id format,
  allowed values, the MR/PR description template, and the one-commit-per-branch rule.
  Auto-loads when about to commit, when naming a branch, or when finishing a logical
  change on a feature branch. Triggers on "commit", "commit message", "branch name",
  "MR/PR description".
---

# Commit & branch conventions

## Branch
```
<TICKET-ID>_<short-kebab-description>
```

## Commit
```
<type>(<scope>): <imperative summary> [<TICKET-ID>]
```
- `<type>` ∈ `feat` | `fix` | `chore`. Anything else → ASK.
- `<scope>` = <YOUR SCOPE RULE — e.g. the component/module/service touched>.
- `[<TICKET-ID>]` always at the end, in square brackets, matching the branch ticket id.

## One commit per branch per repo (amend-as-you-go)
Every feature branch lands as **exactly one commit per repo**. `<main-branch>` below is
filled at run time — read it off the repo's `CLAUDE.md`; never transcribe it here.
```
existing=$(git rev-list --count origin/<main-branch>..HEAD)
if [ "$existing" -eq 0 ]; then
    git add <explicit-paths> && git commit -m "<message>"
else
    git add <explicit-paths> && git commit --amend --no-edit
fi
```
- Review-fix loops also amend: no follow-up "address review" commits.
- The reviewer asserts `git rev-list --count origin/<main>..HEAD` returns `1`.
- **One exception:** a `/fix-ticket` fix on an already pushed branch adds a new `fix(...)`
  commit in each QA round, and a later chart `make` ticket adds a new commit, on the user's
  yes; later passes amend it while unpushed, never a pushed one.
- Never silently rewrite the message. If you disagree mid-flight → STOP and surface it.

## Never commit AI-infra files
`.claude/`, MCP-state dirs, memory files. Use explicit paths in `git add` — never
`git add -A`/`.`.

**Three exceptions, decided by whether a fresh clone would need the file:**
`.claude/agents/**` and `.claude/skills/**` are generated from this repo's `CLAUDE.md` and
are product files. The repo's own `CLAUDE.md` is committable where
`~/.claude/repo-allowlist` says so. Everything else under `.claude/` regenerates or belongs
to your machine.

## MR/PR description template
```
## What
<one-paragraph summary of the change>

## Why
<the ticket goal / problem>

## How
<key decisions; anything a reviewer should look at first>

## Testing
<what you ran; what a reviewer should run>

## Blast radius
<downstream consumers / contracts touched, or "none">

<closing line>
```
> Keep replies/descriptions terse. <Add any house style rule here, e.g. dash usage.>

### Closing line
The description's last line. It closes the ticket when the MR/PR merges, so it takes the
tracker's own form: `Closes #<id>` on GitHub, or the one `~/.claude/tracker.md` states. A
tracker with no closing keyword takes `Ref: <TICKET-ID>`, and the ticket is closed by hand.
Never invent a keyword.

- **More than one repo:** only the last repo in the plan's repo order carries the closing
  line; the others take `Ref: <TICKET-ID>`. That order is the plan's `Repo order:` line, which
  the planner writes in `planner.md` and the fixer-planner in `fixer-planner.md` (read the
  second on a QA fix, or where there is no `planner.md`); never work it out from the layers.
  The MR/PR with the closing line merges last, and its description says `Merge this one last.`
- **Ticket in another repo:** write the full reference, `Closes <owner>/<repo>#<id>` on GitHub.
- **A chart's `make` ticket:** no closing line, only `Ref: <TICKET-ID>`. It closes through an
  approved close item, never through an MR/PR.
