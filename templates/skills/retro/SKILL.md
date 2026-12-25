---
name: retro
description: >-
  Turn a finished session into proposed playbook improvements — where the agent got lost,
  what a check could have caught, what review missed — each naming the playbook file to
  change, most severe first. Proposes first; files only the items you pick and approve. Use
  when the user types /retro.
disable-model-invocation: true
---

# retro — a session into playbook improvements

> Prior art: mattpocock/skills@49dd158 `retro` (MIT), adapted. It keeps the upstream's
> candidate categories, maps each one to a playbook file, and files nothing on its own.

You are proposing changes to the **environment** the agents run in — templates, hooks,
suites, `CLAUDE.md` — so the next run goes better. You are not fixing the session's code.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: which session to read, presenting the ranked list, the `verified:` lines and dropped-candidate notes you add to the candidates file, the user's pick, the poster-batch draft and gate, the read-back of a hand-posted batch.
Dispatched in this flow: reading the transcript and the playbook files, finding, ranking and drafting the candidates → general-purpose (a read-only analyst), code questions → @serena-lookup, tracker writes (filing the picked items) → @poster. Anything not listed inline is a dispatch.

This flow changes no code and no repo file, so its review is your yes to each item and the
poster's read-back.

This run's files go in `<workspace>/.claude/handoffs/retro/<stamp>/`, where `<stamp>` is the
date and time the run started, `YYYY-MM-DD-HHMM`, so a later run overwrites nothing:
`candidates.md`, `poster-batch-4.md` and `poster.md`.

## Steps

Every dispatch sets model and effort from its tier's one ladder row in the `dispatch-weight`
skill, never `low`, and carries the `Dispatched:` line. This session reads no transcript, no
playbook file and no code itself, and files nothing itself.

1. **Dispatch the analyst** — general-purpose, tier `standard` (it reads a whole session
   transcript and the playbook files). Persona: *a cold reader of one session, finding where
   the environment let the agent down*. Limits: read-only; it writes only `candidates.md` in
   this run's folder; it reads transcripts, handoff files, markdown and config files, and
   opens no hook, suite, installer or other code file; it answers no question about code
   itself.

   Which session: this one by default, or the one the user names. A subagent cannot tell which
   session sent it, so the brief says which and carries what finds it:
   - the transcripts folder, `~/.claude/projects/<project>/`, where `<project>` is the path of
     the directory the session ran in, each separator turned into `-`;
   - for this session, two messages the user typed in it, quoted word for word (one, if there
     is only one); for another, its id or path, or words from it that the user gives you;
   - the folders under `<workspace>/.claude/handoffs/` that the session wrote to, if any.

   If it returns `blocked` because it cannot tell which transcript is meant, ask the user which
   one, saying that this sends the analyst again. Its brief carries, word for word, the four
   steps below, `## The six categories` and the last two rules from `## Rules` (redaction, and
   no candidate for its own sake):
   - **Read the session.** Its transcript is the `.jsonl` file in the transcripts folder that
     the brief names by id or path, or the one that holds the brief's quotes. No such file, or
     more than one → return `blocked` with the paths. Read it, then the transcripts of the
     agents it dispatched (`<session-id>/subagents/agent-*.jsonl` in the same folder, where
     `<session-id>` is the transcript's file name without `.jsonl`) and the handoff folders the
     brief names. Read what happened, not what the session said happened: a claim in a summary
     is a lead to check in the tool calls.
   - **Find candidates** in the six categories below. Every candidate cites the moment in the
     session (the tool call or the message) that shows it. A candidate that hinges on a fact
     about code (does a hook or suite check already exist, what does it do) is marked
     `unverified` and carries that question; the analyst does not answer it.
   - **Name the playbook file to change** for each one, and the change in one line. A
     candidate with no file to change is an observation, not a candidate: drop it.
   - **Rank them, most severe first.** Severity is what it cost or would cost on the next
     run: a wrong result shipped beats a wrong result caught, which beats wasted time.
2. **Read only its report, then the candidates file.** For each `unverified` question run the
   `check-code` short check, then dispatch @serena-lookup, one question per dispatch. Put the
   answer under its candidate as one `verified:` line. A candidate the answer contradicts is
   dropped, and the list says it was dropped. Where the answer is `partial` or `blocked`, or
   does not settle the question, keep the candidate and list it as `unverified: <why>`.
3. **Present the list** and stop. Each item reads as a draft issue: a title, the evidence,
   the file, the change. No candidates → say so in one line; nothing is drafted or posted.
4. **File only what the user picks.** Show each picked item's exact text in your reply —
   intent `create ticket`, the draft issue, secrets redacted — and ask for approval, one item
   at a time. A change the user asks for is a new text, shown and asked again. Write nothing to
   the batch until every picked item has its answer. Then write `poster-batch-4.md` in this
   run's folder: the approved items only, word for word, and the line
   `approved: yes — <who/when>`. A declined item never goes into the file. Where the tracker
   adapter keeps tickets as files, ask which `tickets/<effort-slug>/` folder the items go in:
   each item names its file path, `issues/NN-<slug>.md` there, `NN` counting on from the
   highest that folder has ever held, and its text is the whole ticket file. Then dispatch
   @poster at `light` with the batch file's path and its folder. Every item is a create. This
   flow never closes or deletes a ticket. Nothing approved → no batch and no dispatch.
   - **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show
     the user the reason and the items under the last `## Unposted` of `poster.md`, to post by
     hand in file order, and they give you the new ids. **Once they say they pasted it, read the
     tracker back yourself** — a gate read, inline — for each item's text. All there → go on as
     after `done`. Otherwise say what is missing, make no further write, and end with the
     `next-steps` block naming it.
   - **If the batch fails part-way**, read `poster.md` in this run's folder. Re-draft only the
     items under its last `## Unposted`. That is a new payload, shown again and asked again.
     Never send the same batch twice.

## The six categories

| Category | Look for | Usually changes |
|---|---|---|
| **Navigation** | the agent took long to find a file or a fact, or missed a hidden dependency between files | the repo's `CLAUDE.md` (a pointer, not a paragraph), or the agent template that should have named it |
| **A catchable mistake** | an error a hook, a suite check or a linter could have caught. Whether that check already exists, and was unwired or broken, is a code question: mark the candidate `unverified` and ask it. A check that exists is the finding, not a new check | `templates/hooks/`, a test suite, the repo's CI |
| **A review miss** | a defect that got past review | the `review-guidelines` skill, a `<layer>-standards` skill, or the reviewer agent's template. A mechanical rule gets a check instead (row above) |
| **A no-op instruction** | an instruction the agent followed, ignored or contradicted with no change in what it did | the file that holds it — usually a deletion |
| **An expensive tool call** | a call that cost far more than its answer was worth: a whole-file read for one symbol, a full suite for one check | the agent's template or the skill that sent it there |
| **Missing information** | a fact the agent needed and could not reach — a log, a service, a decision | the dispatching command or agent, or the setup docs |

Implementation runs under the most context pressure, review under the least. A standard
belongs with the reviewer, not in every implementer's prompt.

## Rules

- **Never file, edit or commit yourself.** The output is the list. The user picks which items
  become issues, and each is approved one at a time; @poster files them through the tracker
  adapter (`~/.claude/tracker.md`), from the batch the user approved, and nothing else.
- Redact secrets in any evidence you quote: write `<REDACTED>`.
- No candidate for its own sake. An empty category says "nothing found" in one line.

Then the `next-steps` block: the list is what landed (and the ids @poster returned, for any
item filed), choosing the items is the user's, and the next command is the first approved
issue's flow, in a fresh session.
