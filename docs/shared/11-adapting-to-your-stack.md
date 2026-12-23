# 11 — Adapting the layer-chain to your stack

This is the **one adaptation you must get right**. Everything else is defaults you can
take as-is. This is the part that's specific to *your* codebase.

You do **one** thing by hand: name the chain. `/adapt-to-stack` generates the rest from
it. This doc is the *why* behind that flow: what it makes, what it refuses to make, and
why it works that way.

---

## The abstract idea

A non-trivial change rarely lives in one place. It propagates through your stack in a
**fixed order**, layer by layer. Each layer has a natural **specialist**. Name that
ordered chain once, and the whole pipeline falls out of it.

```
   LAYER 1  ──►  LAYER 2  ──►  LAYER 3  ──►  …
   (the thing     (the thing     (the thing
    downstream     that reads     that reads
    depends on)    layer 1)       layer 2)
      │              │              │
   specialist     specialist     specialist
   agent 1        agent 2        agent 3
```

The rule: **each layer depends on the ones before it**. So you implement them in order,
and each layer hands the next a **contract** (the names/shapes it just created).

---

## Worked examples

You define your own; here are some shapes to calibrate against.

**Data-heavy backend** (the shape this playbook was distilled from):
```
database schema  ──►  service / API  ──►  downstream data & reporting
(migrations,          (backend code        (pipelines, warehouse,
 stored procs)         + tests)             analytics consumers)
```

**Product web app:**
```
data model / migration  ──►  backend API  ──►  frontend
```

**Event-driven / microservices:**
```
event contract / schema  ──►  producer service  ──►  consumer services
```

**Library / SDK:**
```
core types  ──►  public API surface  ──►  docs & examples
```

If your change usually lives in one layer, that's fine. You have a one-link chain and a
single specialist. The pipeline still works. It just skips the empty tracks.

---

## How it gets encoded

### 1. Write the chain into the `CLAUDE.md` that owns it — this is the hand-written part

**`/adapt-to-stack` reads the repo's `CLAUDE.md` and nothing else.** No arguments, no
prompts. That is deliberate: a prompt would state the stack a second time, and two copies
can disagree. That second copy breaks *one fact, one layer*, the first rule in
[06-claude-md-layers.md](06-claude-md-layers.md#rules-that-keep-the-layers-healthy).

Which file carries the chain depends on how many repos you have, and
[`../../templates/claude-md/repo.CLAUDE.md`](../../templates/claude-md/repo.CLAUDE.md)
ships **both shapes**. Keep one and delete the other:

| Your situation | Shape | What the repo's `CLAUDE.md` says |
|---|---|---|
| **One repo, every layer** (the usual solo shape) | **A** | the whole chain, in order, plus where each layer lives |
| **One repo per layer, sibling repos** | **B** | this repo's *one* layer, and the contract it reads and writes |

On shape B the cross-repo order also belongs in the workspace `CLAUDE.md`
([`../../templates/claude-md/workspace.CLAUDE.md`](../../templates/claude-md/workspace.CLAUDE.md)),
under a *"sequential implementation chain (mandatory order)"* section. That is the file a
human reads to see the whole picture. The flow never reads it. Run inside a repo, it
generates that repo's layer, from that repo's own file.

**Optionally, name a model per layer.** The chain section takes an optional model against
each layer, as a family alias (`haiku`, `sonnet`, `opus`). If you state one, the flow writes
it into that specialist's `model:`. If you leave it out, the flow omits the field entirely —
and **that omission is what makes the specialist tier-eligible**: the tier row picks model
and effort for each run. It does not mean the specialist inherits whatever you picked for the
session; every dispatch sets both dials precisely so that inheritance never happens. Leaving it out is **the normal day-one
answer**. Three reasons for that on a new repo:

- On day one the repo is a stub. Knowing a layer is mechanical means having worked in it.
- Deriving *schema is mechanical, frontend is design-heavy* from a layer's **name** is the
  artifact guessing.
- **A written-in model is N files to update** the day you change your mind. Omitting it is
  zero.

State one only when you want a **minimum** under that layer — a pin is a minimum: a tier can
raise a dispatch above the pin, never below it. That is usually months later, or on an existing codebase
whose layers you have lived in.

### 2. One specialist agent per layer — generated

The flow copies
[`../../templates/agents/layer-specialist.md`](../../templates/agents/layer-specialist.md)
once per layer and fills in what `CLAUDE.md` already knows:

| Filled in | Where it comes from |
|---|---|
| the **layer name** and the **repo(s)/paths** it owns | the chain section |
| its **build/test commands** | the *build / test / run* section |
| the **contract** it reads from the previous layer and writes for the next | chain **order** — the neighbours either side |
| the **write-core** skill it preloads, on its `skills:` line beside `code-access` | the `<layer>-write-core` generated in step 4, named for the layer |
| every `<…>` placeholder on its **`tools:`** line — today that is `<memory-read-tools>` | the answers the installer recorded in `~/.claude/.playbook-install.json`; with no such record the flow stops and asks you |
| its **model** | the optional per-layer model as a minimum, or omitted so the tier row sets model and effort per run. Pinning one also deletes the template's `# model:` comment, which explains an omission a pinned file no longer has |

**The `tools:` row is not decoration.** An unresolvable name in a `tools:` list is stripped
at launch with **no error**, so a specialist that shipped with the bracket still in it runs,
declares nothing wrong, and quietly does its memory step by skipping it. That is the flow's
failure to fill, not yours to notice.

**Why generated rather than copied by hand:** a specialist file is *facts about this
codebase* — its paths, its build command, its layer — and every one of those facts is
already written down one file away. Copying is transcription, and transcription drifts.

They land in the **repo's own `.claude/agents/`, and they are committed.** Facts about the
codebase are project-scoped ([01-architecture.md](01-architecture.md)). On a team, files in
`~/.claude/` mean every engineer hand-copies them and they drift apart. That is the manual
labour this flow exists to kill.

### 3. One slice-mode variant per layer — generated

The [decompose path](09-decompose-path.md) builds several vertical slices one at a time, and
it dispatches a slice-mode variant of each specialist rather than the specialist itself. The
flow copies
[`../../templates/agents/slice-layer-specialist.md`](../../templates/agents/slice-layer-specialist.md)
once per layer, into the same `.claude/agents/`, as `slice-<layer>-specialist.md`. There is
almost nothing to fill in: the file is an override shell that reads the specialist above and
overrides five things.

**It is generated whether or not you ever decompose a ticket.** Nobody knows at generation
time: the planner sets the slice count per ticket, and the fork lives inside `/start-ticket`,
possibly months later. Making it conditional would mean a new declaration line in
`CLAUDE.md` — and then the flow would be choosing, which is the one thing it does not do. The
price of generating it anyway is one file per layer that nothing ever loads unless a slice
dispatch names it. Because the flow never overwrites, a re-run on a repo adapted before this
existed simply adds the missing variants. That re-run is the upgrade.

### 4. One engineering-standards skill and one write-core skill per layer — generated

Split your engineering standards **by language/layer** so each agent loads only what it
needs (a schema specialist shouldn't carry frontend rules). The flow copies
[`../../templates/skills/engineering-standards/SKILL.md`](../../templates/skills/engineering-standards/SKILL.md)
per layer, into the repo's **`.claude/skills/`**, as `<layer>-standards`. That full standard
is what the per-repo reviewer judges the diff against.

Beside it, the flow copies
[`../../templates/skills/write-core/SKILL.md`](../../templates/skills/write-core/SKILL.md)
as `<layer>-write-core`: about fifteen rules, only the ones that are expensive to get wrong
once the code compiles. The specialist and its slice variant **preload** it through their
`skills:` line, so it is in context for every edit, and they do not load the full standard
while writing. Style, naming and readability stay in the standard, for review to catch. The
write-core sets `user-invocable: false` and never `disable-model-invocation`, because a skill
that sets that field is not preloaded.

**On day one the standards skills are mostly placeholders, and you should expect that.** The
flow can fill in the language and the layer name and no more. The actual rules are yours to
write as you learn what this codebase gets wrong. They are generated anyway, because review
loads that file and the alternative is pointing it at one that does not exist. The
write-core is complete on day one; sharpen it when you learn which mistakes your layer makes.

### What the flow will not generate

| Not generated | Why |
|---|---|
| `CLAUDE.md` | It is the flow's **input**. A flow that generates its own input generates from itself. If it is missing or short a section, the flow **stops**, names what it needs, and points you at [`repo.CLAUDE.md`](../../templates/claude-md/repo.CLAUDE.md). It does not write the file for you. |
| Serena setup | Owned by [the bootstrap](../solo/04-the-bootstrap.md), which has its own conditional verdict. Two steps owning one act is one too many. |
| `commit-conventions` | **Not per-stack.** The branch format, the type/scope rule and the amend-as-you-go loop are identical whatever the language is — one `<scope>` placeholder and a main-branch name. It is a setup-time copy; generating it per repo makes N copies of a workspace-wide convention. |

### It never overwrites, and it tells you what it did

A re-run creates what is missing and **leaves everything existing alone**. Add a fifth
layer and you get that layer's four files. Change the test command in
`CLAUDE.md` and nothing changes automatically.

Diff-and-patch was rejected on purpose. Once real rules are written by hand there is no
reliable boundary between the template's lines and yours, so a patcher that guesses wrong
**destroys hand-written standards silently**. That is the worst failure available here,
because standards are the thing you would least notice going missing.

The honest cost is drift the flow will never fix. So it ends with a report. Like
[the bootstrap's exit test](../solo/04-the-bootstrap.md#the-exit-test), it
**reports every value and classifies nothing**:

| Value | What it means |
|---|---|
| **created** | generated this run |
| **skipped** | already existed, untouched |
| **disagrees with `CLAUDE.md`** | the file names a path, command or layer the chain no longer says. Yours to reconcile |
| **still a scaffold** | the file is still carrying the template's `<PLACEHOLDER>` angle brackets |
| **stale model comment** | a specialist generated before the tier rules landed, whose `# model:` comment **asserts** that the omission means it inherits the session's model. Prose drift only — the tier is set by the dispatching flow, which is installed globally — so reporting it is the whole remedy |
| **missing Skill grant** | a specialist generated before agents were granted `Skill`, whose `tools:` line still lacks it — so it cannot load any skill on demand: not the `tdd` skill a current body points it to, nor the standards skill an older body tells it to load. A real gap, not prose drift. The flow never overwrites the file; you add `Skill` to its `tools:` line by hand |
| **no code-access preload** | a specialist generated before the code access protocol moved into the `code-access` skill: no `code-access` entry on its `skills:` line, its own older copy of the protocol, and no `Serena calls:` line — so the reviewer flags every run it makes. The flow never overwrites the file; you move it aside and re-run the flow, then carry over your own edits |
| **no write-core preload** | a specialist whose `skills:` line has no `<layer>-write-core` entry for its own layer — so it writes by the full standards skill, and a rule moved into the write-core never reaches it. The flow never overwrites the file; the remedy is the same move-aside-and-re-run |

*Created* and *skipped* are what the flow **did** and are exclusive. The other six are what
it **found**, and can appear together on one row.

**Still a scaffold** costs no state at all — no timestamps, no ledger. **The convention that
makes a template fillable is what makes un-filled-ness detectable.** It is read on the
generated **agents** as well as the standards skills, and the two mean opposite things: on a
skill a leftover bracket is expected and honest, because the rules are yours to write; on an
agent it is a defect that never announces itself.

### 5. Wire the order into `/start-ticket`

The planner allocates tracks and the orchestrator dispatches the specialists **in chain
order**. The template command
[`../../templates/commands/start-ticket.md`](../../templates/commands/start-ticket.md)
already does this generically. You just list your layers.

A layer with no specialist yet, or a repo where this flow has not run, is not a stop: the
dispatch falls back, as the
[fallback dispatch](../../templates/skills/dispatch-weight/SKILL.md) section of the
`dispatch-weight` skill says. Running this flow is what replaces the fallback with the specialist.

---

## The alignment gate

When a change touches **two or more** layers, add a cheap consistency check before
review: do the layers agree on the shared names/types/contract? (The field the schema
added ↔ the property the service maps ↔ the member the consumer reads.) This is the
`@aligner` role generalized. For a single-layer change, skip it.

---

## Checklist

The first item is yours. The rest are read off the flow's report.

- [ ] The repo's `CLAUDE.md` states my chain as an ordered list of layers — shape A or
      shape B, and on shape B the workspace `CLAUDE.md` carries the cross-repo order.
      (The new-branch workflow is not there in either shape; it is in the global
      `CLAUDE.md` — see [06](06-claude-md-layers.md).)
- [ ] The report shows **one specialist created per layer** in `.claude/agents/`, each with
      its paths and build/test commands filled in from that file.
- [ ] The report shows **one slice-mode variant per layer** in `.claude/agents/`, beside its
      base specialist — generated even though no ticket has decomposed yet.
- [ ] The report shows **one standards skill and one write-core skill per layer** in
      `.claude/skills/`.
- [ ] Nothing came back as **disagrees with `CLAUDE.md`** — or if it did, I reconciled it
      by hand.
- [ ] I know which **standards skills** are **still a scaffold**, and that filling those in
      is mine and not the flow's.
- [ ] **No generated agent** came back as **still a scaffold**. On an agent that is the
      flow's failure to fill, not mine — a bracket left on `tools:` is stripped at launch in
      silence — so it goes back to the flow rather than into my editor.
- [ ] Nothing came back as **stale model comment** — or if it did, I know it is prose drift
      in a specialist generated before the tier rules landed, and that the behaviour is
      already correct.
- [ ] Nothing came back as **missing Skill grant** — or if it did, I added `Skill` to that
      file's `tools:` line by hand.
- [ ] Nothing came back as **no code-access preload** — or if it did, I moved that file
      aside, re-ran the flow, and carried my own edits over.
- [ ] Nothing came back as **no write-core preload** — or if it did, I moved that file
      aside, re-ran the flow, and carried my own edits over.
- [ ] `/start-ticket` dispatches the specialists in order.

---

## Why this doc exists

The flow tells you *what to run*. This tells you *why the output looks like that*: why
`CLAUDE.md` is the only input, why `model:` is usually absent, why a re-run refuses to
touch what you have written, and why the day-one standards skills are almost empty.

You need that the first time the report says **disagrees with `CLAUDE.md`** and you have to
decide which of the two is wrong.

---
> **Last verified against:** Claude Code `2.1.226` — August 2026
