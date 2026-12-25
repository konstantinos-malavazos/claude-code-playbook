# 10 — Memory hygiene: deliberate memory

The memory pillar only stays valuable if it stays **signal-dense**. Two flows keep it
that way. The principle behind both: **nothing enters or survives in memory un-reviewed.**

Both are about a *day's* knowledge — what you concluded, and whether it aged well. A
repo's structure is not memory's job — see
[why there is no bulk encoder](#why-there-is-no-bulk-encoder).

---

## `/end-of-day` — daily nomination

At the end of a working day, scan the day's session transcripts and extract **durable
conclusions** worth keeping:

- root causes,
- negative / staging findings ("X doesn't work because Y; here's what we ruled out"),
- cross-repo blast-radius facts,
- reusable recipes,
- settled decisions.

An agent scans the transcripts and drafts each candidate, deduped against existing memory and
passed through `memory-lint`, to a review file. The session presents them **one at a time**,
and `@memory-writer` writes one **only on per-item approval**. With no memory server, the flow
says so and stops before the scan.

The bar is **high**: 0–5 candidates on a normal day, and **zero is a correct outcome**.
Most of what happens in a day is not durable knowledge. If everything gets nominated, the
memory becomes a junk drawer and retrieval quality collapses.

What *doesn't* go in:

- in-flight ticket state (that's what handoff files are for — scratch space, never a durable store),
- anything already recorded in code, git history, or a CLAUDE.md,
- facts that only matter to today's conversation.

---

## Why there is no bulk encoder

The rule: **Serena reads structure live; memory keeps only what reading the code would not
tell you.** How a repo is layered, which symbols matter and what implements what are all
one Serena call away, and always current. A memory copy of them goes stale with the next
commit and still ranks first in a query. So nothing reads a repo into memory in bulk.

Three patterns from a bulk encoder are still worth reusing in any long batch job:

- **A fresh worker per batch.** No single context holds the whole job. Each worker does one
  batch and exits, and the orchestrator keeps one line per batch.
- **The auditor holds no write tool.** A worker's report is a claim, including the parts
  where it grades itself. An auditor that cannot write cannot repair its own findings, so
  the evidence that the audit worked survives.
- **The progress marker moves only after a batch is verified.** A batch the worker called
  clean but nobody re-checked is unverified, not clean.

---

## `/garden-memory` — periodic staleness report

Run monthly, or when retrieval feels off. It is **read-only** — an agent does the sweep, and the session only shows the report. The sweep lists the stored memories, says how many it
checked and whether that was all of them, and writes a dated report, one row per finding,
each with a proposed action and a Decision column. A finding that no memory entry can fix is
report only. A repo whose main branch cannot be told is a row too, with the line to add to the
workspace `CLAUDE.md`; it does not stop the run. It checks:

- every `source_files` path still exists, case-exact, on the repo's main branch (a `contract`
  memory's path may be on another workspace repo's), and says why a miss is one: a case
  mismatch, a rename, a delete, or a path that was never there;
- every backticked code symbol in the content still exists on main, with misses confirmed
  through Serena;
- the stored memory still passes the `memory-lint` rules, which catches vocabulary drift;
- near-duplicates: the same type, plus a similar title or overlapping `source_files`.

The staleness report is now the health signal. `/garden-memory apply <date>` walks the
open rows one at a time, shows the exact entry, and `@memory-writer` writes it only on your
yes. Run it again to pick up what is still open. **Never delete.**
Usage alone never justifies marking a memory obsolete.

---

## Why this discipline pays off

An un-gardened memory decays two ways. It fills with noise, so retrieval returns junk. It
also goes stale, so it returns confidently-wrong old conclusions. The daily gate stops the
first. The periodic staleness report stops the second. Together they're the difference
between a memory you trust on ticket N+50 and one you've learned to ignore.
---
> **Last verified against:** Claude Code `2.1.226` — August 2026
