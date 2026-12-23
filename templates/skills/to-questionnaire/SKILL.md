---
name: to-questionnaire
description: >-
  Turn a decision you cannot answer alone into a questionnaire for one other person to
  fill in — async, or together in a meeting. Use when the answer is a fact somebody else
  holds, and neither the code, the docs nor your own judgement can settle it.
disable-model-invocation: true
---

# To questionnaire — pull the answer out of the person who has it

The fourth kind of open question. `research` reads documents, `grilling` asks the human in
the room, `task` gets someone to *do* something. This one asks someone what they **know**.

> Prior art: Matt Pocock's `to-questionnaire` skill (MIT). Re-derivation: same three steps
> and document shape, with the repo's own file convention instead of a fixed path.

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the two-exchange interview about the send, reading the writer's `writer.md` and relaying its coverage rows, one read of the finished questionnaire against the step-2 list.
Dispatched in this flow: finding the repo's notes convention and writing the questionnaire file → general-purpose (a writer), code questions → @serena-lookup. Anything not listed inline is a dispatch.

This flow changes no code. Its review is your one read of the questionnaire against the step-2
list, then the user's own read before they send it.

## Grill the send, not the subject

Interview the user about the **send** only — who it goes to, and what they need back. They
can always answer that. They cannot answer the subject. That is why there is a questionnaire.

1. **Who is it going to?** One exchange: the recipient's role, what they know, their
   relationship to the user. This sets the tone and how much context the document carries.
2. **What do you need back?** One exchange: the decisions or facts blocked on this person.
   Done when you have a concrete list of what the user must walk away able to decide.
3. **Dispatch the writer** — general-purpose, tier `standard` (it reads around the repo to
   find the notes convention, then writes one file). Every dispatch sets model and effort from
   its tier's one ladder row in the `dispatch-weight` skill, never `low`, and carries the
   `Dispatched:` line. This session finds no convention and writes no questionnaire itself.
   Persona: *a careful writer of questions for a recipient who was not in the room, aimed only
   at the gap*. Limits: it writes only two files, the questionnaire at the path
   `## Where the file goes` gives and `<workspace>/.claude/handoffs/to-questionnaire/writer.md`;
   it reads notes, markdown and config files, and opens no code file; no git, no tracker, no
   memory. Its brief carries both answers (the recipient, and the list of what the user must
   walk away able to decide), the line **Every question targets the gap** below,
   `## Where the file goes`, `## The document` and the first sentence of `## Stop condition`, word
   for word. A
   fact about code the Context paragraph needs: run the `check-code` short check, then
   @serena-lookup, and put its answer in the brief; the writer asks no code question itself.
   In `writer.md` it puts the `Dispatched:` line first, then one coverage row per item from
   step 2, naming the question that covers it, and says so plainly if an item has none. Neither
   the line nor the rows go in the questionnaire: a third person reads that. It returns the
   questionnaire's path in `sites:` and `writer.md`'s in `detail:`.

**Every question targets the gap.** A question the user could answer themselves is padding,
and padding is what makes a recipient skim.

## Where the file goes

**Match whatever convention the repo already uses for notes**, the same rule
[`research`](../research/SKILL.md) follows. If there is none, put it beside the ticket's
handoffs, or, with no ticket, in `<workspace>/.claude/handoffs/to-questionnaire/`. Name the
path in your report either way. A questionnaire nobody can find was not written.

## The document

Order questions **most-important-first**, because async means you may get only one pass.
Group them under `##` themes once there are more than a handful.

```markdown
# <Title>

**Purpose:** why this exists and the decision riding on it.

**From:** <user> — **To:** <recipient> — **How your answers will be used:** <where they go>

## Context
One paragraph, for a recipient who was not in the user's head. Enough to answer well.

## How to answer
Deadline and rough effort. Partial answers and "I don't know" are useful — flag anything
you are unsure of rather than skipping it.

## <Theme>

### <One question, one idea — never compound>

_Why this matters: <one line, only where the question could be misread.>_

>

## Anything else?
Anything we did not ask that we should know?
```

The `>` under each question is the answer stub. Leave it empty. A recipient types into it.

## Stop condition

Stop when the file exists and **every item from step 2 is covered by a question**. The
writer's coverage rows in `writer.md` say whether it does. Check them: read the questionnaire
once against the step-2 list, then relay the rows. Where an item has no question, or a question
is compound or one the user could answer, re-dispatch the writer for that only: ask first, and
propose one tier up. Then give the user the path and ask them to read the file before sending
it. Sending it is the user's, not yours.

**Then the `next-steps` block.** The file by path; **who it goes to**, by name, and that
sending it is theirs; and what resumes when the answer lands — the ticket or the flow that was
blocked on it, with its id filled in. There is no command to run until the reply arrives, so
say that rather than leaving the field out.
