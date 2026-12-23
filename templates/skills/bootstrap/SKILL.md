---
name: bootstrap
description: >-
  Scaffold a decided-but-empty repo until the implementation pipeline's preconditions are
  true — the stub, CLAUDE.md, Serena if the verdict calls for it, the layer specialists,
  the tracker adapter check, two memories — then run every check once and report. Use
  when charting has closed with a named stack, or the user says "bootstrap the repo" /
  "scaffold it" / "make the repo real". NOT for a project that already held code before the
  map (that is /adopt), and NOT for choosing a stack.
disable-model-invocation: true
---

# Bootstrap — make the preconditions true, then report

This is **stage 3** of the solo path. Everything has been decided and nothing has been
built. You make it real, prove it, and hand over a report.

> The stage is **the bootstrap**. The output is a **report**. The stage can finish while
> the report is red.

**Decide nothing.** Every choice this stage needs was made one stage earlier. If you find
something that genuinely needs deciding, **stop and say so**. That is the backwards step,
and it is the human's to take.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the five-precondition check with the map and tail-ticket reads, the allowlist questions, registering, starting and indexing the Serena server, the adapter check, the memory and handover asks, the poster-batch, memory-entry and commit-message drafts, the report print from `seam-report.md`, the checkpoint line.
Dispatched in this flow: scaffold and `CLAUDE.md` → general-purpose (the no-specialist fallback in `dispatch-weight`), the allowlist line → general-purpose (a light writer), the symbol check → @serena-lookup, specialists → general-purpose running the `adapt-to-stack` skill, seam checks → the seam checker (general-purpose, defined in step 8 below), memory writes → @memory-writer, the session's own git changes → @git-operator (pipeline agents keep the git their charters give them), tracker writes → @poster. Anything not listed inline is a dispatch.

## Before the first step

**First, refuse existing code.** If the map issue's Notes carry an `Adopted:` line, or there
is no map issue and the repo already holds code, stop and point at
[`/adopt`](../adopt/SKILL.md). Bootstrap scaffolds, and **scaffolding over existing code is
the one thing it must not do**. `/adopt` does that project's setup instead. The stub an
earlier run of this stage scaffolded is not existing code: on a pitch-born map a re-run
[skips that step](#safe-to-re-run) and carries on.

Five things must already exist. Check all five before touching anything.

| | Where it comes from | If it is missing |
|---|---|---|
| The repo, holding no code but this stage's own stub | the kill gate created it | **You scaffold; you never create.** Stop. A local-markdown project's folder with no git repo yet is not missing: step 2 runs `git init` there. |
| The stack, named | charting's tail, ticket 1 | Stop. Charting is not finished. |
| The layer chain, named | charting's tail, ticket 1 | Stop. Same reason. |
| The Serena verdict | charting's tail, ticket 1 | Stop. Do not assume *yes*. |
| The bootstrap checks — build, run, test, symbol | charting's tail, ticket 2 | Stop. You have nothing to prove anything with. |

**The last four come from a map that charting closed as done.** On a hosted tracker the map
issue is closed; on a local-markdown tracker line 1 of `map.md` reads
`State: closed — done, <date>`, and that line is what closed means there. An open map, or one
closed as abandoned → stop and say which.

**Do not fill a gap by choosing.** A missing stack is not an invitation to suggest one. It
means the stage before this one has not finished. Say which of the five is missing and stop.

## The line — where you work alone, and where you stop

You work **alone inside the repo**. You **stop** for everything else.

> **Before every write, ask one question: does this land inside the repo you are
> bootstrapping?**
>
> - **Inside it** → **dispatch it.** Print the notice; ask only where the `orchestrator-mode`
>   Approval rule asks.
> - **Anywhere else** → **stop.** Show what you are about to write and where, and wait.

Apply the test to the path in front of you, every time. **Do not carry a list of known
crossings.** A list is right until something new starts writing somewhere new, and then it
is silently wrong.

Two clarifications that make the test decidable:

- **Reads are unrestricted.** The line is about writing. Reading a global config, a
  template, or the tracker adapter is free.
- **A write with no path is outside.** Memory has no path. Neither does a tracker comment.
  If you cannot answer *"is this inside the repo folder?"* with a path, the answer is
  **outside**, and you stop.

The reason, in one sentence: **everything inside a fresh git repo is undoable with
`git checkout .`, and nothing outside it is.**

## The eight steps

In order. Steps 2–8 each need something the one before them produced. Step 1 does not.
It is first because it is the only one that is not yours to do.

| # | Step |
|---|---|
| 1 | **Ask** the allowlist questions, and wait |
| 2 | Scaffold the stub |
| 3 | Write the repo's `CLAUDE.md` |
| 4 | Index Serena — **only if the verdict says yes** |
| 5 | Generate the layer specialists and the stack skills |
| 6 | **Verify** the installed tracker adapter |
| 7 | Write the two memories |
| 8 | Run every check, report once, stop |

### 1 — Ask the allowlist questions, and wait

`~/.claude/repo-allowlist` is outside the repo, so this is the line, and the line says
**stop**. The file holds one line per repo, found by its remote. Ask, show the exact line you
propose to add, and **wait for an answer.** Do not add a line on their behalf, and never
assume an answer.

| Ask | Field | Because |
|---|---|---|
| **May I push branches of this repo?** | `push` | Otherwise every push from this repo is blocked. |
| **Is this repo's `CLAUDE.md` its own — would a fresh clone need it?** | `own-claude-md` | Step 3 writes that file and step 8's commit stages it. |
| **Only where the push answer is yes and the branch is `main`, `master` or `develop`: may that push land on it?** | `trunk-push` | Without a yes that push is blocked. |

The branch in the third question is the one step 3 records; read it now, the way step 3 does
(a gate read). The line is `<remote-fragment> <push> <own-claude-md> [<trunk-push>]`, each
answer `yes` or `no`. The fragment is a piece of the url `origin` holds
(`git config --get remote.origin.url`), specific enough to match this repo only, as in
`github.com/<owner>/<name>`.

- Every answer *no* → no line: an unlisted repo is already blocked.
- A folder with no `origin` has nothing to key a line on: ask nothing, and every answer counts
  as *no*.
- A line for this repo already there → ask nothing; its fields are the answers. Read the file
  to find that line, and take no answer from any other.

**No yes on the line, no write.** After it, you still do not write the file yourself: dispatch
the no-specialist fallback (`dispatch-weight`), general-purpose at tier `light`, persona *a
careful writer appending one approved line and nothing else*, `tdd: not applicable — config`.
Its Limits: write only `~/.claude/repo-allowlist` and its handoff file (step 2 says which
parts of the fallback apply); append exactly the line you showed and change no other line; no
git change, no memory write, no tracker write. A *no* to the line, or no answer, dispatches
nothing.

**Ask before you scaffold, not when you hit the wall.** Everything after this step runs
unattended. Stopping in the middle of it to ask is worse than asking first.

A *no* is a valid outcome, not a failure. You carry on. Where the `CLAUDE.md` answer is *no*,
the final commit stages neither `CLAUDE.md` nor the generated agents. Say so in the report.

### 2 — Scaffold the stub

**No git repo there yet** (`git rev-parse --git-dir` fails, as where nothing made one for a
local-markdown project) → first dispatch @git-operator at tier `light` with the repo path, the
one command `init` and the handoff folder `<workspace>/.claude/handoffs/bootstrap-<repo>/`.

Run the framework's own generator. Then create **one folder per layer of the chain**, each
empty but for a `.gitkeep`.

- **Write no application code.** There is no application. A generator skeleton that builds
  and starts is the whole deliverable of this step.
- The folders are placeholders that step 5 will point agent files at. Getting one wrong
  costs a `git mv`. Leaving it out costs a specialist that names a path which does not exist.
  Git does not track an empty folder, so without the `.gitkeep` a fresh clone loses the path.

**Steps 2 and 3 are one dispatch.** You write neither the stub nor `CLAUDE.md` yourself.
Dispatch the no-specialist fallback (`dispatch-weight`): general-purpose at tier `standard`
(the generator's output, one folder per layer and `CLAUDE.md` are more than three files),
persona *a careful scaffolder who runs the generator, makes the folders and writes only what
step 3 lists*, `tdd: not applicable — generated files`. Its brief carries step 2's two bullets
and the `.gitkeep` rule, step 3's six-thing table verbatim, and the values for that table that
you read off the map's tail tickets and Notes (all but the branch, which it detects). Its
Limits: write only inside the repo being bootstrapped, plus its handoff file; no git change;
never push; no memory write. Detecting the branch the repo ships from stays its job (step 3,
third row).

**This stage has no ticket, no plan and, before step 4, no index**, so its two fallback
dispatches (this one and step 1's writer) replace those parts of the fallback: the inputs are
the brief alone; no commit rules, since the agent makes no git change; no Serena block and no
`code-access` paragraph, under code-access escape 1, *not indexed* (`check-code` first runs at
step 4); no build-and-test gate, since step 8 runs the checks. The handoff is
`<workspace>/.claude/handoffs/bootstrap-<repo>/scaffold.md`, or `allowlist.md` for the writer.

### 3 — Write the repo's `CLAUDE.md`

Shaped on `templates/claude-md/repo.CLAUDE.md` — written by the dispatch above. That file sits
in the playbook clone and is not installed: the brief gives its full path where you know it, and
otherwise the table below is the whole shape. Six things must land in it:

| | |
|---|---|
| The stack | as named by the tail |
| Build / test / run commands | as written by the tail |
| **The branch this repo ships from** | **detect** it — `git symbolic-ref refs/remotes/origin/HEAD`, and where that is unset, as on a repo with no commit yet, the folder's current branch (`git branch --show-current`) — do not ask. This is the only place it lives. The global `CLAUDE.md` holds the workflow that reads it |
| The layer chain | you are **copying** it, not choosing it |
| **The Serena verdict**, and one line of why | this is the only place it lives |
| **The settled names** | **copy** them from the map's Notes, which charting pruned at the tail. This is the second and final home — see *One name per thing* in the `charting` skill. **None is a valid answer**: an effort that settled no names leaves the section empty, and the seam still passes |

Keep it lean: the facts that stop a wrong turn, not a description of the repo. Step 5
reads the chain back out of this file, and the seam reads the verdict out of it.

### 4 — Index Serena, if the verdict says yes

**Read the verdict from the `CLAUDE.md` you just wrote.** Do not decide it, and do not
default to indexing because indexing seems harmless.

| Verdict | What you do |
|---|---|
| **yes** | Set Serena up on the repo with the `check-code` skill — activate and onboard it, or on route C start the repo's own server; plumbing, you run it — then dispatch the tail's symbol check to @serena-lookup and confirm it returns **real results**, not empty. On route C a new repo is not in the server list yet: `bash install.sh serena-wire`, run from the playbook clone, adds it. That writes outside the repo, so the line applies: show the command and wait. |
| **no** | Skip the step. Record it in the report as *skipped — verdict no*, which is a pass, not a gap. |

**A sparse index on a real stub is a red check, not a retry.** Report it and move on. Never
fall back to globbing the tree or reading whole files to compensate.

### 5 — Generate the layer specialists and the stack skills

The agents and skills your chain needs, one set per layer. **Dispatch a general-purpose agent
running the `adapt-to-stack` skill**, at tier `standard` (one folder of files per layer is
more than three files), persona *a generator who runs `adapt-to-stack` exactly as written
and creates only what is missing*. It reads the `CLAUDE.md` step 3 just wrote and generates
them, and each specialist names the folder step 2 created for its layer. What it produces is
that flow's contract, stated once in its own file — this step does not restate the count. Its
Limits: write only the agent and skill files that skill names; no git change; no memory
write.

- **Call the generation flow. Do not reimplement it.** How these files are written is not
  this stage's business. This stage owns *when*: after the chain exists and the folders
  are on disk.
- **If the generated files land outside the repo, the line applies.** Show them and wait.
- **If the agent comes back `blocked` or with a question** (a hand-install has no memory tool
  names to fill in), show it to the user, take the answer and dispatch step 5 again. It only
  creates what is missing, so the second run is safe.

### 6 — Verify the tracker adapter

Read `~/.claude/tracker.md` and confirm it is the adapter for **this project's** tracker.

> **Verify, never install.** Installing an adapter is a global setup act, and it already
> happened. The kill gate wrote a map into a tracker a whole stage before you ran.

The failure this catches is silent and normal: work on one tracker, home projects on
another. If the installed adapter is the wrong one, or missing, that is a **red check**.
Report it. Do not install one to make the check pass.

### 7 — Write the two memories

| | |
|---|---|
| **Memory one** | *What this project is and who it is for.* **Charting already wrote it.** Confirm it exists; do not rewrite it. |
| **Memory two** | **Why this stack, why this chain, and what was ruled out.** |

**Memory two contains no facts.** Do not restate the stack name, the chain, or the
commands — all three are in `CLAUDE.md`, which is loaded every session, while a memory is
retrieved by meaning. Write only the reasoning, which lives nowhere else. Write it as type
`ruling` (importance 9, one owner project); the memory-lint hook blocks a write with no type
tag.

Memory is outside the line, and you write none yourself. **Draft each memory you will write**
(memory two; memory one is only confirmed) into
`<workspace>/.claude/handoffs/bootstrap-<repo>/memory-batch.md`, writing the file anew, one
entry each with every field the writer takes: `title`, `content`, `context`, `keywords`,
`type` (`ruling`), `importance` (`9`), `tags`, `project_ids` (the one project, by id or name),
`source_files` and, in a multi-repo workspace, `source_repo` (the folder name, under the
workspace, of the repo the `source_files` are relative to; with none, the repo the memory is
about). **Show the exact text of every entry before anything is written, and wait.** On a yes,
add the line `approved: yes — <who/when>` to the file and dispatch @memory-writer at tier
`light`, handing it the path of that file and its folder. With no memory server installed the
writer skips: say so in the report, do not look for memory one, and seam row 7 reads
`skipped — no memory server`, which is a pass.

### 8 — Run every check, report once, stop

The last step is the exit test, below, run by the seam checker defined at the end of this
step. Green is every row `pass` or `skipped`. **On a green report, and only then, one
commit**: explicit paths, never `git add .`, made by @git-operator, never by you.

**The `add` list comes from `git status --short -uall`**, a gate read: the repo held nothing
before this stage, so every file it names goes on, one by one. Leave out secrets (`.env`, key
files), dependency and build-output folders, `.claude/` except `.claude/agents/` and
`.claude/skills/`, `.serena/`, `.forgetful/` and `MEMORY.md`. Where step 1's `CLAUDE.md`
answer was *no*, leave out `CLAUDE.md` and the generated agents too.

Draft the message, `chore(bootstrap): scaffold <repo> for the solo path`, into
`<workspace>/.claude/handoffs/bootstrap-<repo>/commit-msg.txt`, and dispatch @git-operator at
tier `light` with: the repo path; the expected starting branch (the one `CLAUDE.md` records);
the exact command list, `add <each explicit path>` then `commit -F <that file>`; the message
file's path; the handoff folder; and, where the `CLAUDE.md` answer was *yes*, that the repo's
`CLAUDE.md` is allowed — without that sentence it refuses the commit. Nothing left to add, as
on a re-run of a finished repo → no commit: say so, and go on to the handover. **A commit that
comes back `blocked` or `failed` stops there**, with no handover: report it verbatim;
`/bootstrap` runs again once it is fixed. Red commits nothing: on day one the recovery is to
delete the folder and start again, and there is nothing worth keeping in history.

**The review of what this stage writes is the seam checker's run**, which reads `CLAUDE.md`
and the specialists. The review of each memory, tracker write and allowlist line is the user's
yes on the exact text.

**Then, green only, the handover.** Look for an open task titled exactly
**Run /bootstrap (fresh session)** — charting opened it when the map closed. Propose closing
it, and opening one task titled exactly **Run /cut-backlog (fresh session)**, claimed to the
user, unless one is already open. Both are tracker writes, so the line applies: draft them as
**one poster batch** into `<workspace>/.claude/handoffs/bootstrap-<repo>/poster-batch-8.md`,
writing the file anew, one item per write, each with its intent, its target and its exact
text — a `close` item naming the incoming task by its literal id, a `create ticket` item with
`key: cut`, and a claim item whose target is `#{cut}`. On a local-markdown tracker each item
names its file path, the `create ticket` path carries its number, one past the highest there
has ever been in that folder, and its text is the whole ticket file. **Show the batch, every
item exactly as it will post, and wait.** On a yes, add the line
`approved: yes — <who/when>`; then dispatch @poster at tier `light`, handing it the batch
file's path and its folder. No incoming task — a map charted before handover tasks existed —
closes nothing, so the batch has no `close` item; still propose the outgoing one. **Red writes
nothing to the tracker**, and the incoming task stays open.

- **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show the
  user the reason and the items under the last `## Unposted` of `poster.md`, to post by hand in
  file order. A `#{<name>}` still there takes the id `poster.md` lists for it, or that of the
  ticket they have just made for it, and they give you the new ids. **Once they say they pasted
  it, read the tracker back yourself** — a gate read, inline — for each item's text or state.
  All there → go on as after `done`. Otherwise say what is missing, make no further tracker
  write, and end with the `next-steps` block naming it.
- **If the batch fails part-way**, read `poster.md` in the batch's folder. Re-draft only the
  items under its last `## Unposted`, with the real ids in place of any placeholder whose
  creator posted. That is a new payload, shown again and asked again. Never send the same
  batch twice, and never change an item's text to get it through.
- **`partial` with nothing under `## Unposted`** means the stored text or state differs from
  what was sent. Show the user its `stopped at:` line, make no further tracker write, and end
  with the `next-steps` block naming it.

#### The seam checker

Defined here once; `/adopt`'s setup and `/add-feature`'s seam check dispatch the same agent.
It is a read-only general-purpose agent at tier `standard`. The criterion: it reads more than
three files and runs the build, so it is borderline and goes up.

- **Persona:** *a read-only verifier running the seam checks exactly as listed, judging nothing
  else.*
- **Tools:** the `check-code` Environment block. Where the Serena verdict is *no*, there is
  none, and the brief names code-access escape 1, *not indexed*.
- **Brief:** the rows the dispatching flow wants (for this stage, the seven in the report
  below), each by number, name and what proves it; here also every check the tail wrote, each
  counted under the row it proves (build, run and test under row 2, the symbol check under
  row 4); the `CLAUDE.md` path; the map's id, where there is a map (row 3 matches the names on its Notes
  against `CLAUDE.md`, read through the adapter); `~/.claude/tracker.md` for row 5; that row 7
  is `skipped — no memory server` where none is installed; and the instruction to run **every**
  check and not stop at the first red.
- **Limits:** it may run only the build, run and test commands `CLAUDE.md` names; it edits no
  file; it makes no git change, no memory write and no tracker write; it writes only
  `seam-report.md` in the dispatching flow's handoff folder (`<handoff>/seam-report.md`).
- **Return:** `status` and `detail: <handoff>/seam-report.md`. That file holds one `pass`,
  `skipped` or `FAIL` row per check, each with its evidence, and the dispatching session reads
  it (a gate read).

## The exit test

Dispatch the seam checker (step 8) on the seven rows below and on **every** check the tail
wrote. All of them. Every time. You run no seam check yourself.

> **Do not stop at the first red.** This is deliberate, not an oversight. It is the one
> instruction here most likely to get "helpfully" corrected: **the human classifies the
> failure by counting the reds**, and they cannot count what you did not run. The checker's
> brief says so too.

Print **one** report from its rows, in this shape:

```markdown
## Bootstrap report — <repo>

| # | Seam check | Result | Evidence |
|---|---|---|---|
| 1 | The stack is named | pass | `CLAUDE.md` line N |
| 2 | The stub builds and runs | pass / FAIL | the command, and its output |
| 3 | The layer chain and the settled names are declared | pass | `CLAUDE.md` line N, and the names on the map's Notes matched against it |
| 4 | Serena matches the verdict | pass / skipped — verdict no / FAIL | the symbol query, and what came back |
| 5 | The tracker adapter matches this project | pass / FAIL | which adapter is installed |
| 7 | Two memories exist | pass / skipped — no memory server / FAIL | their titles |
| 8 | The layer specialists exist | pass / FAIL | the base specialist's path per layer |

<N> of 7 pass.
```

A `skipped` row counts as a pass.

**Seven rows, not eight. Item 6 — *the backlog exists* — is stage 4's**, and this report
cannot speak to it.

**Every row carries evidence.** A `pass` with nothing beside it is an opinion. The whole
value of the report is that the human can check it without re-running anything.

**Then classify nothing and stop.** A red check is either a wrong check or a wrong stack,
and which one it is decides whether the map gets reopened. That judgement is the human's.
It is the most expensive one on this path, and it is not yours to pre-empt, not even as a
suggestion at the bottom of the report.

## Where you stop

Five stops, and none of them is a failure of the stage:

| You stop when | And you say |
|---|---|
| **Step 1, before anything else** | the allowlist questions, and the exact line you propose to add |
| A write lands outside the repo | what you are about to write, and where |
| One of the five inputs is missing | which one, and that charting is not finished |
| The report is done | nothing more — no classification, no fix, no re-run |
| Something genuinely needs deciding | what it is, and that it is a decision, not a step |

## Stop condition

**The stage is done when the report exists**, plus one commit if it is green. Not when
every check is green.

A red report is a *finished* stage. This stage's job is to produce the verdict, not to
guarantee it is a good one. A stage that keeps working until everything passes is a
stage that will quietly change a decision to get there.

**Both reports end with the `next-steps` block, and their commit lines are opposites.**
Green: the commit's sha and what it staged, the handover task linked by id as the user's,
and `/cut-backlog` in a fresh session because cutting re-reads the whole map. Name under
*Yours now* anything left over: a commit or a handover item that did not go through, and on a
local-markdown tracker the handover's ticket files, which are uncommitted. Red: **nothing committed**, and why;
the failed rows the user has to classify as a wrong check or a wrong stack; and that
`/bootstrap` is safe to re-run once they have, because every finished step skips itself.

## Safe to re-run

**A session that dies partway is resumed by running `/bootstrap` again.** Each step checks
the disk and skips itself. Nothing records where you stopped; you re-derive it by looking.

| # | Step | What it leaves, so a re-run can skip it |
|---|---|---|
| 1 | Ask the allowlist questions | this repo's line in `~/.claude/repo-allowlist`. All *no* leaves no line, so they are asked again |
| 2 | Scaffold the stub | the stub, and one folder per layer |
| 3 | Write `CLAUDE.md` | `CLAUDE.md` |
| 4 | Index Serena | the index — or *verdict no*, which `CLAUDE.md` records |
| 5 | Generate the specialists | the agent and skill files. **Already idempotent** — `/adapt-to-stack` creates what is missing and never overwrites |
| 6 | Verify the tracker adapter | **nothing** |
| 7 | Write the two memories | the two memories |
| 8 | Run every check, report | the commit and the open *Run /cut-backlog (fresh session)* task — **green only**. A re-run that finds that task open opens none |

**Do not write a progress file.** Not `.claude/bootstrap-progress.md`, not a marker line in
`CLAUDE.md`, not anything else. It is a second copy of what the disk already says, and it
can be wrong while the disk is right.

**One exception: the handover task.** The open, claimed *Run /cut-backlog (fresh session)*
task is a to-do on the tracker the user already watches, and `/cut-backlog` closes it. It is
not a progress record: a re-run still re-derives every step from the disk, and the commit
stays the tell that stage 3 finished.

**The report is not written anywhere either**: a file for it is the progress file under
another name. The seam checker's `seam-report.md` is not that file: it is how the checker
hands its rows back to this session, and a re-run never reads it. To find out whether stage 3 finished, run it again: every step skips itself,
every check runs, and the report prints.
