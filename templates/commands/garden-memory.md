---
description: Periodic memory staleness report — checks stored memories against their repo's main branch and the lint, writes a dated report, and changes nothing without a per-row approval.
argument-hint: "[apply <YYYY-MM-DD>]"
---

Find the memories that have gone stale. The report run is **read-only**. Memory changes
only in `apply` mode, on approved rows, and only through `@memory-writer`. Never delete a
memory.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the argument and memory-server checks, the Serena server start, the report-row walk, the per-row approval, the Decision column, the memory-batch draft and gate, the read of `memory-writer.md`, the checkpoint line.
Dispatched in this flow: the dump, the `garden_check.py` run, the Serena confirmation and the report draft → general-purpose (a read-only gardener), memory writes → @memory-writer. Anything not listed inline is a dispatch.
Every dispatch sets model and effort from its tier's one ladder row in the `dispatch-weight`
skill, never `low`, and carries the `Dispatched:` line. This session runs no script and makes
no memory call itself. The review is the user's per-row yes.

**Before either mode, two checks.**
- `$ARGUMENTS` is empty or `apply <YYYY-MM-DD>`. Anything else, `apply` with no date, or a
  date with no report under `<workspace>/.claude/memory-garden/` → say which, name the two
  forms and stop.
- Look for the memory server's tools in your own tool list (on Forgetful,
  `mcp__forgetful__*`, loaded or deferred). None → say `memory skipped: no memory server`,
  dispatch nothing and stop; run it again once the server is there.

## Report (`$ARGUMENTS` empty)
**Dispatch the gardener** — general-purpose, tier `standard` (it spans every repo the
memories name). Persona: *a gardener checking stored memories against main, proposing only*.
Its brief carries the `check-code` Environment block, and, word for word, the five steps and
everything on proposed actions below them. Limits: it queries memory and writes none; it starts
no server; it writes only `<YYYY-MM-DD>.json`, `<YYYY-MM-DD>.md` and, on a failed run,
`<YYYY-MM-DD>.stderr.txt`, all under `<workspace>/.claude/memory-garden/`. It returns the
report's path and its coverage line, or `status: blocked` with why. On route C, start the
server of each repo in the workspace before the dispatch (`check-code`).

1. **List the memories.** Load `memory-schema` first. There is no list-all tool: page through
   `get_recent_memories` to its end, reading its arguments from `how_to_use_forgetful_tool`
   before the first call, never guessing them; then query per project for any the paging could
   not reach. Keep each memory once, by `id`. Save them page by page to
   `<workspace>/.claude/memory-garden/<YYYY-MM-DD>.json` as one JSON array, one object per
   memory as the server returns it: `id`, `title`, `content`, `context`, `keywords`, `tags`,
   `importance`, `project_ids`, `source_files` and, in a multi-repo workspace, `source_repo`
   (the repo's folder name under the workspace). Coverage is `full` only when the paging
   reached the end; a query is not exhaustive, so anything else is `partial`. Running out of
   room: leave the array valid with what you have, run steps 2-5 on it, and report `partial`
   with the next page's arguments.
2. **Run the `memory-lint` skill's `garden_check.py`** on the dump (`python` or `python3`,
   whichever runs):
   ```bash
   python3 ~/.claude/skills/memory-lint/garden_check.py \
     <workspace>/.claude/memory-garden/<YYYY-MM-DD>.json --workspace <workspace>
   ```
   Exit `0` means the run completed, whatever it found, a `setup` row included: go on. `2`
   means it could not read the dump, the workspace or its vocabulary. On any exit but `0`,
   save its stderr to `<YYYY-MM-DD>.stderr.txt` and return `status: blocked` with that path.
   It never calls the memory server. It finds each repo's main branch in the workspace
   `CLAUDE.md` `Main branch per repo` table, else `refs/remotes/origin/HEAD`; neither gives a
   `setup` row, never a guess.
3. **Read its rows**, one per finding, tab-separated, no header:
   `memory_id <TAB> check <TAB> finding <TAB> proposed_action`. `check` is `setup` or one
   of four checks:
   - `a-source-files`: every `source_files` path exists, case-exact, on the repo's main branch
     (`git ls-tree`); a `contract` memory's path may be on another workspace repo's main branch
     instead. A miss is explained as a case mismatch, a rename (`git log --follow -M`), deleted,
     or never there;
   - `b-code-symbol`: every backticked code symbol in the content still exists on main;
   - `c-lint`: the lint, re-run on the stored memory, catches vocabulary drift;
   - `d-duplicate`: near-duplicates: the same type, plus a similar title or overlapping `source_files`.

   A `setup` row says the memory's repo or its main branch could not be told, so checks `a`
   and `b` did not run for it. It is a row of the report and never stops the run.
4. **Confirm the `b-code-symbol` rows (action `confirm-via-serena`) in one Serena pass** —
   `find_symbol` on the missed symbols only, each in its memory's own repo: activate that
   project first (route C: that repo's `mcp__serena-<key>__*` tools). A symbol Serena finds is
   not stale: drop its row. A repo Serena cannot reach keeps its rows, marked `unconfirmed`,
   report only.
5. **Write the report** to `<workspace>/.claude/memory-garden/<YYYY-MM-DD>.md`. First the
   `Dispatched:` line; then `memories checked: <n>` and `coverage: full` or `partial` (partial:
   why, the paging tool used, and the next page if there is one). Then one table row per
   finding — memory id, title, check, why, the proposed action, and a **Decision** column, left
   empty, or `n/a` where there is no entry to write. A report of that date that already holds
   Decisions keeps them, matched by memory id, check and finding.

A proposed action is the exact `@memory-writer` entry it would become — the kind, the target
id and, for an `update`, only the fields to change, word for word — or **report only** (`n/a`):

- A path renamed or in the wrong case → `update: <id>` with the whole corrected
  `source_files`. Where the finding says the new path is gone too, treat it as deleted.
- A path deleted → `update: <id>` that replaces or drops it. `obsolete: <id> superseded_by:
  <id>` only where another memory replaced this one. Neither, or a type that needs
  `source_files` would be left with none → report only.
- A path that never was, or a symbol confirmed missing → `update: <id>` where the right name
  is plain from the repo, else as for a deleted path.
- `c-lint` → `update: <id>` with the fields the FAIL names.
- A near-duplicate → merge, one row: `update: <id>` on the survivor, and
  `obsolete: <id> superseded_by: <id>` on the other, pointing at the survivor. Linking two
  stored memories has no entry: report only.
- A `setup` row asking for `source_repo` → `update: <id>` carrying `source_repo`, where you can
  tell which repo holds its files; else report only.
- Report only, too: a `setup` row about the main branch, `re-run the check`, and anything to
  leave as it is.

**Usage alone never justifies obsolete.** A memory nobody has queried can still be the one
that saves the next investigation.

**Back from the gardener.**
- `status: blocked` → show the user its reason and the stderr. Sending the gardener again is a
  repeat, so ask before you do, naming the tier.
- A `setup` row about a main branch is the user's to close, by hand. Show them the one line for
  `<workspace>/CLAUDE.md`, under `## Main branch per repo`: `| <repo> | <branch> |`, the repo
  filled in (where the row there names a branch that does not exist, correct it). Then
  `/garden-memory` again.
- `coverage: partial` → say so, with the count. Where the report names a next page, send a
  second gardener at the same tier for the rest (`pass: continue 1`, and on): it adds those
  pages to the same dump and redoes steps 2-5 on the whole.

## Apply (`$ARGUMENTS` = `apply <YYYY-MM-DD>`)
Open that day's report and go through its rows in this session. The Decision cell says what a
row still needs:

| Decision | Means | This run |
|---|---|---|
| empty | not answered | ask |
| `skip` | the user put it off | ask |
| `blocked: <line>` | the writer refused it | ask again |
| `yes` | approved, no outcome recorded | into the batch, not asked |
| `skipped: <why>` | approved, not written | into the batch, not asked |
| `written` | done | leave |
| `no` | rejected | leave |
| `n/a` | report only | leave |

Ask one row at a time: show the exact `@memory-writer` entry it would add and take an explicit
yes, no or skip, and write the answer into the cell. One yes covers one row, never a batch; a
merge is one row, and its one yes covers both its entries. A blocked entry that needs other
words is drafted anew and shown, and on a yes it replaces the row's proposed action. Never
delete.

Then make one memory batch. Copy the entries of every `yes` and `skipped:` row, word for word
and in report order, into `<workspace>/.claude/memory-garden/memory-batch-<YYYY-MM-DD>.md`,
written anew each time so no older `approved:` line carries over. Every entry carries its kind
(`update: <id>` or `obsolete: <id> superseded_by: <id>`) and its target id; nothing else is
added. Show the file's exact text; on the user's yes to it, add the line
`approved: yes — <who/when>` and dispatch `@memory-writer` (tier `light`, with the
`Dispatched:` line) with the file's path and `<workspace>/.claude/memory-garden/` as its
handoff folder. No yes to the text → nothing is sent, and a row they withdraw there is marked
`no` or `skip`. No such row → no batch and no dispatch.

Then read the last `## Run` section of `memory-writer.md` in that folder — the short return
cannot say which entry was which — and set each batched row: `written` only where it reports
every entry of the row as written; else `blocked: <its line verbatim>` or `skipped: <why>`.
`result: skipped …` → say `memory skipped: no memory server`; nothing was written, so each
batched row is `skipped: no memory server`. A `blocked` entry stays unwritten: re-draft only
the entries not written into a new batch, show it again, and ask before the writer runs again.
A run with no section leaves its rows `yes`; sending an update or an obsolete twice adds no
second memory.

## Then say what they do now

End with the `next-steps` block: the report's full path and its coverage; after an apply, the
ids `@memory-writer` returned and any `blocked` row; the rows still open (empty, `skip`,
`yes`, `blocked`, `skipped`), listed by what each would do, because none of them happens
without the user; any `CLAUDE.md` line for them to add; the next command — `/garden-memory
apply <YYYY-MM-DD>` while any row is open, and once none is, `/garden-memory` where a line was
added, else none, because this runs on a period rather than on a queue; this session — apply
reads the report from disk, so a fresh one works too; and nothing to commit — the report lives
under `.claude/`, which is never staged.
