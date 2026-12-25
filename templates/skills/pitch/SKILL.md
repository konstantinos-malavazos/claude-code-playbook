---
name: pitch
description: >-
  Put a raw idea through a one-hour kill gate and come out with a verdict — build, kill,
  or park. Six questions asked one at a time, two cold search subagents, three hard kills,
  and an anonymised third-party judge. Use when the user has an idea and no repo — or a
  folder /adopt sent back as an unjudged ideas-file entry — or says "is this worth
  building" / "should I build this" / "pitch this" / "kill or build". NOT for work that
  already has a ticket or a spec, a project with real code you want to continue (/adopt),
  or one feature on an existing product (/add-feature).
---

# Pitch — the burden of proof is on the idea

The user makes the case. You do not have to be talked into saying no.

This is **stage 1** of the solo path: it answers *is this worth building at all?* and ends
in a verdict — **build**, **kill**, or **park**. About an hour. Everything downstream
assumes it ran.

> The stage is **the kill gate**. The skill is **`/pitch`**. The output is a **verdict**.
> Three names, never merged.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the ideas-file read, the six questions, reading the two search reports, the case for killing and your verdict, the park-trigger ask and test, the repo owner and name ask, the ideas-file entry draft, the case file, the poster-batch draft and gate, the read-back of a hand-posted batch, the checkpoint line.
Dispatched in this flow: the two searches → the research agents the `research` skill describes, the verdict → @pitch-judge, the ideas-file entry → general-purpose (a light writer), its review → general-purpose (read-only), tracker writes (the repo, its labels, issue #1, its first ticket) → @poster. Anything not listed inline is a dispatch.

## Before the first question

**Read the ideas file.** This skill does not know where it lives. Use the path the user has
already given in this session or written down — in their `CLAUDE.md`, for example.
Otherwise ask them for it once, now, before question zero.

If this idea — or something close enough that the user would recognise it — is already in
there, say so **before** question zero, and say which kind of entry it is:

| Found as | What you do |
|---|---|
| **killed** | Name it, quote the recorded reason, and ask what is different now. Do not refuse to run; past-you is allowed to be wrong. But the burden just went up. |
| **parked** | Name it and check the trigger. If the trigger has fired, this is a resumption. If not, ask what changed. |
| **unjudged** | Nothing special. This is the inbox and you are about to empty this entry. |
| **built** | Point at the repo. The user may have forgotten. Stop and check before doing anything else. |

If the file does not exist yet, create it on the first verdict, not now.

## The six questions

**One at a time. Wait for each answer.** Do not batch them, do not present them as a form,
and do not answer any of the human-owned ones yourself.

| # | Question | Who answers | Spawns an agent |
|---|---|---|---|
| 0 | **What does this idea's value rest on?** — novelty, execution, or the building itself | human | no |
| 1 | What is it, and who is it for? | human | no |
| 2 | Does it already exist? | `/research` subagent | **yes — cold** |
| 3 | What is the smallest thing you could build that would tell you this works? | human | no |
| 4 | What is the hard part? | `/research` subagent | **yes — cold** |
| 5 | What does it cost you if you never build it? | human | no |

**Only 2 and 4 spawn agents.** An agent on the others is cost with no return, and the gate
has to stay cheap enough that the user keeps running it.

**"Just me" is a complete answer to question 1.** Do not push for an audience the user does
not claim to have.

**Question 5 informs and never kills.** For a project built for fun the honest answer is
"nothing", and that is fine.

**On question 3, push on size — once, properly.** The first answer is almost always too
big. Ask what could be cut and still teach them the same thing. If after real pushback they
still cannot name a first version, that is hard kill 1 and it fires.

## Question zero governs everything after it

Ask it **first**, before either search. The user commits to the class before they know
which question is loaded. Classify afterwards and a novelty idea quietly becomes an
"execution" idea the moment the search finds a competitor.

The answer sets two things.

**Which hard kills are armed:**

| Class | Armed |
|---|---|
| **Novelty** — the value is that nobody has done this | all three |
| **Execution** — plenty have done it; theirs will be nicer, simpler, or just theirs | 1 and 3 |
| **The building itself** — fun, or learning | 1 only |

**How you brief the search subagents:**

| Class | Question 2's brief | Question 4's brief |
|---|---|---|
| **Novelty** | *Hunt for a killer.* Find the closest existing thing and judge honestly whether it is good. | Find whether anyone has solved the hard part, and how. |
| **Execution** | *Find what exists and what is good about it.* This is inspiration, not a verdict. | Same. |
| **The building itself** | Light touch — what exists, for reference only. | Find whether the hard part is tractable at hobby scale. |

## Briefing a cold search

Both searches are `/research` subagents. **Do not write new search-agent templates.** That
skill exists and does exactly this. **State the role in one line as you dispatch** — a cold
searcher answering this one question — and that line plus the named skill is the whole
persona. It is the reason this dispatch needs no template and never will. Each one runs at
tier `standard`: set model and effort explicitly from that row of the `dispatch-weight`
ladder, and carry the `Dispatched:` line.

**They run cold, and that is the point.** A fresh subagent never heard the user's
enthusiasm, so it cannot mirror it.

**Each writes its findings to a file** in `<workspace>/.claude/handoffs/pitch-<slug>/`:
`search-exists.md` for question 2, `search-hard-part.md` for question 4. `<slug>` is a short
kebab name for the idea, taken from question 1. The poster batch and `poster.md` go in the
same folder.

**The interview carries on while they search, so you own checking on them.** Tell the user
how long you expect each to take as you dispatch it, and check at each multiple of that. A
search that never came back is not a verdict of "nothing found", and questions 2 and 4 arm
two of the three hard kills: write no verdict until both reports are in, unless a hard kill
has already fired. A search that died, or is far over with no file to show, goes to the user:
send it again (a repeat, so it asks first) or wait.

> **Never tell a search agent how the user feels about the idea**, how excited they are,
> what verdict you are leaning towards, or what you hope it finds. Give it the question,
> the class-appropriate brief above, and nothing else.

Give it a **question, not a topic** — *"is there an existing open-source tool that does X
for Y, and is it any good?"*, not *"look into competitors"*.

## The three hard kills

Apply these **mechanically**. They are not weighed, not scored, and never balanced against
how much the user wants to build the thing. That is what *hard* means.

| # | Hard kill | Fires when | Armed for |
|---|---|---|---|
| 1 | **No first version** | after real pushback on question 3, they still cannot name the smallest thing that would teach them whether this works | every class |
| 2 | **It already exists and it is good** | the claim was novelty, and question 2 found the thing, and it is good | novelty only |
| 3 | **The hard part is the whole project** | the unknown *is* the idea, nobody has solved it, and there is no cheap way to find out if it is possible | novelty, execution |

**When one fires, say so plainly and stop weighing.** Do not soften it, do not offer three
ways to rescue the idea, and do not carry on to the next question hoping it balances out.
Record it and go to the verdict.

**A hard kill that has fired cannot be un-fired — by you, by the user, or by the judge.**

**A fired kill also skips the judge.** Where one has fired before the judge is dispatched,
write the case for killing, say **KILL** and which kill fired, and go straight to the ideas
file: ask for no verdict, build no case file, dispatch no judge. Nothing could change it.

## Order of operations — the reveal is the mechanism

This sequence is not a suggestion. Some of what stops this gate flattering the idea is
nothing but *when* things happen.

```
   read the ideas file
        │
   Q0 ──► class fixed  ──► arms the kills, briefs the searches
        │
   Q1 ──► human
   Q2 ──► COLD /research subagent   ── never told how the user feels
   Q3 ──► human, you push on size
   Q4 ──► COLD /research subagent
   Q5 ──► human
        │
        ├── a hard kill has fired ──► case for killing ──► KILL: no judge,
        │                             straight to the ideas-file entry
   ┌────┴──────────────────────────────────────────────┐
   │  1. you write THE CASE FOR KILLING — every time    │
   │  2. you commit to YOUR verdict                     │
   │  3. ONLY THEN do you ask for the user's            │
   │  4. either verdict PARK → ask for the trigger      │
   └────┬──────────────────────────────────────────────┘
        │
   build the CASE FILE ──► dispatch pitch-judge ──► independent verdict
        │
   resolve ──► BUILD │ KILL │ PARK
        │
   write the ideas-file entry     ── always
   on BUILD: create the repo, seed issue #1
```

**Step 1 is unconditional.** Write the best argument against the idea before any verdict,
even for ideas you like, even when you are about to say build. Not a caveat paragraph — the
strongest case you can actually make.

**Step 2 before step 3, always.** If the user goes first you will agree with them. Commit in
writing, then ask. This is the strongest mechanism here and it costs nothing.

## Dispatching `pitch-judge`

`@pitch-judge` runs **once, automatically**, as part of the gate, unless a hard kill has
already fired. Never on demand. An appeals court the user can invoke is a reprieve-shopping
machine. It runs at tier `heavy` — a verdict is depth — with model and effort set explicitly
from that row of the `dispatch-weight` ladder, so the verdict never swings with the session.

**Its charter fixes its return**, so the prompt carries no return contract and its final
message is the verdict in full. Put the `Dispatched:` line at the top of the prompt, above the
case file.

**It receives a case file, never a transcript.** A relabelled conversation identifies itself
in about two lines: one side asks every question, one side says *let me go and search*. Work
out who is who and the judge is back to deferring to the user.

**The judge gathers no evidence, so it cannot read a file.** The case file goes **in the
dispatch prompt itself**, not on disk. How that is enforced is
[`pitch-judge.md`](../../agents/pitch-judge.md)'s business.

Build it exactly like this:

```markdown
## The idea
<one paragraph — what it is, who it is for>

## Class
<novelty | execution | the building itself>

## The questions, answered
1. What is it, and who is it for? — <the settled answer>
3. The smallest version that would prove it — <the settled answer>
5. What it costs if never built — <the settled answer>

## Search report: does it already exist?
<the subagent's findings, verbatim>

## Search report: what is the hard part?
<the subagent's findings, verbatim>

## Verdict 1
<verdict + reasoning>

## Verdict 2
<verdict + reasoning>

## Park trigger          ← only when Verdict 1 or Verdict 2 is park
<the trigger as named, or: none named>
```

**Rules for building it:**

- **A park in either verdict means the trigger is asked for first** (*Park requires a
  trigger*, below), and the file carries the answer.
- **No dialogue.** Settled answers only. Nothing that reads as a turn in a conversation.
- **No attribution anywhere.** Not in the answers, not in the search reports, not in the
  verdicts. Strip *I think*, *you said*, *the user*, *I searched* — anything that names a
  side.
- **Randomise which verdict is 1 and which is 2**, every run. If they came out identical,
  say so in a `## Note` line rather than fabricating a difference.
- **Verbatim search reports.** Do not summarise them into your own framing; that is your
  voice leaking into the judge's evidence.

## Resolving the verdict

Rules 1 to 3, in this order, pick the verdict: stop at the first that applies. Rule 4 then
tests a park.

| | Rule |
|---|---|
| 1 | **Any hard kill fired — by you, the user, or the judge** → **KILL**. No appeal, no weighing, no exceptions. |
| 2 | **You and the user agreed** → that verdict, unless the judge dissents to *kill*, which carries. |
| 3 | **You and the user disagreed** → **the judge breaks the tie.** This is where it earns its keep, and it is not rare. |
| 4 | **The verdict is park** → apply the trigger test below, asking for the trigger now if nobody has. It may become a kill. |

The judge counts in **both** directions: it confirms, it breaks ties, and it can kill
something you and the user both approved.

## Park requires a trigger

> **To park, the user must name a thing that will end, and that they will notice ending.**

Not a length of time. A thing that ends.

| | |
|---|---|
| *"after the house move"* · *"when the March crunch is over"* · *"once the baby sleeps through"* | park |
| *"when things calm down"* · *"when I have more time"* · *"eventually"* | **kill** |

**When to ask:** before the judge is dispatched, where your verdict or the user's is park, so
the case file carries it. Where neither was, and the resolved verdict is park, ask then.

**No trigger means kill**, said plainly and recorded with its reason. Ask once, accept a
real answer, and do not help the user manufacture a trigger. Offering candidate triggers is
how park swallows the whole gate.

Say the thing that makes this bearable, out loud: **a kill is a recorded no, not a
deletion.** They can have the idea again in a year, read why past-them said no, and disagree
with better information.

## Writing the ideas file

Always, on every verdict. The user picks the path, and it must be
**private and backed up with history**. Never `~/.claude/`: dotfiles get published, they are
not backed up, and this is personal data rather than configuration.

| Entry | Records |
|---|---|
| **unjudged** | the idea, and the date it arrived. The inbox. |
| **parked** | the idea, the trigger, and the date |
| **killed** | the idea, **which rule killed it** (which hard kill, or the reasoning), and the date |
| **built** | the idea, the repo, and the date |

Write the reason at the length past-them will need in a year, not the length that is
convenient now.

**You draft the entry; you do not write the file.** The ideas file is a record with history,
so changing it is a file edit, not your own state. Draft the exact entry inline, then dispatch
`general-purpose` at tier `light`, persona *a careful writer changing one ideas-file entry and
nothing else*. Its Limits: write only the ideas file; where this idea has an **unjudged** or
**parked** entry, replace that one entry (quote it in the brief) with yours, otherwise append
yours, creating the file if there is none; change no other line; run no git. Its review is a
second `general-purpose` agent at `light`, read-only: it reads the entry against your draft
and confirms that no other line changed.

**On a kill or a park that entry is the whole of what landed, so end with the `next-steps`
block**: which entry was written and where, nothing to run, and no next command. Where the
ideas file is in a git repo the entry is an uncommitted edit there: name the file under
*Yours now*, and committing it is the user's. Otherwise say there is nothing to commit. On a
park, name the trigger as the thing that reopens it — noticing it is the user's, not yours. A
verdict with no next line reads as an unfinished conversation.

## On a build verdict

1. **Confirm the repo owner and name with the user.** Ask; do not pick one and announce it.
2. **Draft the map for issue #1.** It arrives filled in, not empty. Otherwise charting opens
   by asking what the project is, an hour after the gate was told.

| Section | What you write |
|---|---|
| **Destination** | Fixed on this path: *a backlog of work units on a scaffolded repo that passes the seam.* Charting never asks. |
| **Notes** | The premise — what it is, who it is for, the class, and **the smallest version**. That last line then sits in front of the user every session. |
| **Decisions so far** | Empty. |
| **Not yet specified** | The hard part, **only if too vague to phrase as a question**. |
| **Out of scope** | Deployment, hosting, CI, release. |

3. **The hard part becomes the map's first ticket**, typed `research` — you already found it
   and phrased it sharply, so the fog rule makes it a ticket rather than fog. `research`
   runs unattended, so charting has work in flight from its first session. Too vague to
   phrase means it goes to *Not yet specified* instead.
4. **Post all of it as one poster batch.** You write nothing to the tracker: draft the batch
   (`orchestrator-mode`, Where work goes) into
   `<workspace>/.claude/handoffs/pitch-<slug>/poster-batch.md`, writing the file anew. One item
   per write — its intent, its target and its exact text — in this order. Every item after the
   first names the repo `<owner>/<name>` in its target: you are not inside a clone of it (on
   GitHub, `--repo <owner>/<name>`).
   1. `create repo (private)`. Its text is the exact command,
      `gh repo create <owner>/<name> --private`, with no other flag (on another tracker, the
      adapter's own create-repo command).
   2. `label`: create `<LABEL-PREFIX>:map`, and in a second item `<LABEL-PREFIX>:research` when
      there is a research ticket. A new repo has neither, and GitHub refuses to apply a label
      that does not exist. Each item's text is the adapter's label-create command, written out
      (GitHub: `gh label create "<LABEL-PREFIX>:map" --repo <owner>/<name>`). Where the
      adapter's `label` verb has no create step (Jira, GitLab), the batch carries no item 2.
   3. `create map`: label `<LABEL-PREFIX>:map`, `key: map`, the text from step 2. Posted into
      the empty repo, it is issue #1.
   4. `create ticket`, only where there is a research ticket: parent `#{map}`, label
      `<LABEL-PREFIX>:research`, the text from step 3. The poster links it to the map.

   On a local-markdown tracker there are no `label` items, and the map and the ticket each name
   a file path under the repo's local folder, which you ask the user for:
   `<folder>/tickets/<name>/map.md` and `<folder>/tickets/<name>/issues/01-<slug>.md`. Each
   item's text is the whole file, the ticket's with `Type: research`.

   Where the adapter has no command that creates a repo, as on local markdown, there is no
   item 1: the folder stays local unless the user has made a repo for it. Posting the map file
   makes the folder where it is missing.

   On a shared tracker, show the batch first, ask, and add `approved: yes — <who/when>`; the
   adapter says whether the tracker is shared. Then dispatch @poster at `light`, with the batch
   file's path and its folder.
   - **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show
     the user the reason and the items under the last `## Unposted` of `poster.md`, to post by
     hand in file order. A `#{<name>}` still there takes the id `poster.md` lists for it, or
     that of the ticket they have just made for it, and they give you the new ids. **Once they
     say they pasted it, read the tracker back yourself** — a gate read, inline — for each
     item's text or state. All there → go on as after `done`. Otherwise say what is missing,
     make no further tracker write, and go to step 5.
   - **If a batch fails part-way**, read `poster.md` in the batch's folder. Re-draft only the
     items under its last `## Unposted`, with the real ids in place of any placeholder whose
     creator posted. That is a new payload, shown again and asked again where the rule above
     asks. Never send the same batch twice, and never change an item's text to get it through.
   - **`partial` with nothing under `## Unposted`** means the stored text or state differs
     from what was sent. Show the user its `stopped at:` line, make no further tracker write,
     and go to step 5.
5. **Write the built line** into the ideas file, pointing at the new repo — drafted by you,
   written and reviewed as above. It is written once the repo exists, even while a later item
   is still to post. With no repo, write no `built` line: say the verdict is **build**, that
   nothing records it yet and what failed, and draft the batch again once that is fixed.
   **On a local-markdown tracker** no new repo is owed: the line points at the folder, and
   it is written once `map.md` is in it. With no `map.md` there, it is the no-repo case above.
6. **Stop.** Charting is the next session, not the rest of this one.

**Then the `next-steps` block.** The repo and its issue #1 by name and url (on a local-markdown
tracker, the folder and its `map.md`, which stands for issue #1 from here on), plus the ideas file's
`built` line. A new hosted repo has nothing to commit, because it is created empty on
purpose; but where the ideas file is in a git repo the `built` line is an uncommitted edit
there, and on a local-markdown tracker the map and ticket files are uncommitted too: name each
under *Yours now*. Anything the batch did not post goes there as well. For a hosted repo, also
give under *Yours now* the clone command, `gh repo clone <owner>/<name>` (on another tracker,
`git clone` with the new repo's url), and say to start the next session inside that clone; on
local markdown, inside the folder. The next command is `/charting` against issue #1, in a fresh
session, because charting is sized to one. Where issue #1 does not exist yet, there is no next
command until it does.

## Stop condition

The gate is done when a verdict is recorded in the ideas file, and on *build*, when the
repo exists with a seeded issue #1 (on a local-markdown tracker, when the folder holds the
seeded `map.md`). A batch that did not post in full ends the run with the
`next-steps` block naming what is missing.

**It is not done when you have run out of questions.** An hour of conversation that ends
without a recorded verdict is the exact theatre this gate exists to prevent.
