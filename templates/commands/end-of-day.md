---
description: Daily memory nomination — harvest the day's durable conclusions, dedupe, approve each individually.
---

Harvest today's durable knowledge into memory. Do it deliberately, with a high bar.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the memory-server check, the draft-file read, the one-at-a-time approval interview, marking each answer in the draft, the memory-batch draft and gate, the read of `memory-writer.md`, the memory query that checks an unreported write, the checkpoint line.
Dispatched in this flow: transcript reading, dedupe, lint and drafting → general-purpose (a read-only miner), memory writes → @memory-writer. Anything not listed inline is a dispatch.

## Sequence
Every dispatch sets model and effort from its tier's one ladder row in the `dispatch-weight`
skill, never `low`, and carries the `Dispatched:` line. This session scans no transcript and
writes no memory itself. The review is the user's per-item yes.

**First, is there a memory server?** Look for its tools in your own tool list (on Forgetful,
`mcp__forgetful__*`, loaded or deferred). None → say `memory skipped: no memory server`,
dispatch nothing and go to the ending. Where the harness says a configured server failed to
connect, say that too.

1. **Dispatch the miner** — general-purpose, tier `standard` (it reads a whole day of
   transcripts and queries memory). Persona: *a cold reader of today's transcripts,
   harvesting only durable conclusions*. Limits: read-only; it queries memory and writes
   none; it writes only its draft file under `<workspace>/.claude/memory-review/`. A miner
   that cannot query memory drafts nothing and returns `status: blocked`. Its brief carries,
   word for word, the five steps below and `## The bar`:
   - **Scan** the session transcripts of `<date>` (the `.jsonl` files under
     `~/.claude/projects/`) for durable conclusions. `<date>` is the local calendar date of
     the run, or the date the user names. An `/end-of-day` interview is not a source. Each
     conclusion gets its memory type:
     - root causes and traps — `gotcha`,
     - negative / staging findings ("X doesn't work because Y; here's what we ruled out") —
       `investigation`,
     - cross-repo blast-radius facts — `contract`,
     - reusable recipes — `recipe`,
     - settled decisions — `ruling`.
   - **Filter out** anything that's NOT durable knowledge:
     - in-flight ticket state (handoff files already covered that),
     - anything already in code, git history, or a CLAUDE.md,
     - facts that only matter to today's conversation.
   - **Dedupe** each candidate against existing memory (query first).
   - **Draft** the survivors to `<workspace>/.claude/memory-review/<date>.md` (`<date>-2.md`,
     `-3` and on where that name is taken), each as a `new` memory-writer entry with its full
     field set — `title`, `content`, `context`, `keywords`, `type`, `importance`, `tags`,
     `project_ids`, `source_files` — using the `memory-schema` skill (tag by functionality,
     never by ticket id). `project_ids` holds the owning project's id, looked up. In a
     multi-repo workspace add `source_repo` too: the name of the repo's folder under the
     workspace, the repo the `source_files` are relative to (with none, the repo the memory is
     about). Add `key:` / `links:` only to tie two entries of the same batch together.
   - **Lint** each draft by hand, as the `memory-lint` skill shows, as a `create_memory` call
     with the type in `tags`. A FAIL → fix the draft, or re-type it (`ruling` and
     `investigation` need no `source_files`). One that still fails is dropped, never shown.
     With no survivor, still write the file, saying `0 candidates`, and report that.
2. **Read only its report, then the draft file.** `status: blocked` → say why and go to the
   ending. `0 candidates` → go to the ending.
3. **Present one at a time** for explicit approval. Mark `decision: yes` or `decision: no`
   under the entry. Never write a no, and nothing is written to memory before the user's yes on
   that item. On a no, take that entry's `key:` out of every other entry's `links:`.
4. **One memory batch.** Copy the yes'd entries, word for word and in draft order, into
   `<workspace>/.claude/memory-review/memory-batch-<date>.md` (`-2`, `-3` and on where that
   name is taken; never write over a batch): the entries only, no `decision:` or `Dispatched:`
   line. Show the user the file's exact text; they may still edit or drop an entry. A dropped
   one leaves every `links:` too, and changed text is shown again. On their yes, add the line
   `approved: yes — <who/when>` and dispatch `@memory-writer` (tier `light`, with the
   `Dispatched:` line) with the file's path and `<workspace>/.claude/memory-review/` as its
   handoff folder. It writes the entries as approved and returns their ids. No yes'd entry →
   no batch and no dispatch.
5. **Read what happened** in the last `## Run` section of `memory-writer.md` in that folder:
   the short return cannot say which entry was which.
   - `result: skipped …` → `memory skipped: no memory server`; nothing was written. Keep the
     batch. Once the server is back, ask, then send that same file again, unchanged.
   - An entry not written (a lint FAIL, a missing field, a refused call) → show it with the
     writer's line. Re-draft only the entries not written, into a new batch; a `links:` key
     whose entry is already written becomes that entry's id. Show it, add its own `approved:`
     line on a yes, and ask before the writer runs again.
   - A link skipped on a written entry → say so. Never send a written entry again.
   - No section for this run → some entries may be stored. Query memory for each title, and
     leave out what is there before anything is sent again.

## The bar
0–5 candidates on a normal day. **Zero is a correct outcome.** If everything gets
nominated, the memory becomes a junk drawer and retrieval quality collapses. When in
doubt, leave it out.

## Then say what they do now

End with the `next-steps` block: the memory ids `@memory-writer` returned, and the draft file's
path for anything still un-approved; the candidates still waiting on a per-item yes, because
none of them lands without one, and any approved batch not yet written, by path, to be sent to
`@memory-writer` once what stopped it is fixed; no next command — the day is done (where the
memory server did not connect before the scan, `/end-of-day` again the same day, once it is
up); this session, no fresh one needed; and nothing to commit, since memory is not a repo
artifact. **On zero candidates say exactly that.** Zero is a correct outcome, and an ending
that simply stops reads like the scan failed.
