# Agent templates

Copy the ones you want into `~/.claude/agents/` and fill in the `<PLACEHOLDERS>`.

## Anatomy of an agent file

```markdown
---
name: my-agent                # kebab-case; how you @-mention it. No ":" — reserved
description: >-               # WHEN to use it — the harness reads this to route work
  One or two sentences describing exactly when this agent should run and what it
  produces. Be specific about inputs (which handoff files it reads) and outputs.
tools: Read, Grep, Glob, Write, Edit, Bash   # ONLY the tools this agent needs
model: haiku | sonnet | opus   # a family alias; a pin is a minimum under the dispatch tier
---

<the system prompt: the agent's role, its scope, the exact steps it follows,
what it must NEVER do, and where it reads/writes handoff files.>
```

**Only `name` and `description` are required.** Every other field is optional. But the
harness supports far more than the four above, and a field you cannot see is a field you
cannot choose. The full set:

| Field | What it does | Used here? |
|---|---|---|
| `name` | Identity; hooks receive it as `agent_type`. The filename need not match | ✓ all |
| `description` | When Claude should delegate to it | ✓ all |
| `tools` | Allowlist. **Inherits every tool if omitted** — including every MCP server | ✓ all |
| `disallowedTools` | Denylist. Applied **first**, then `tools` resolves against the remainder | — |
| `model` | `sonnet` / `opus` / `haiku` / `fable`, a full id, or `inherit`. **Defaults to `inherit`** | omitted by all but three agents; the dispatch row sets both dials; a pin is a minimum |
| `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan` | — |
| `maxTurns` | Caps agentic turns. The way to make an agent that weighs but cannot act | ✓ `pitch-judge`, `decision-steward` |
| `skills` | Skills preloaded into its context at startup — full content, not just the description | ✓ `code-access` on every Serena agent; `<layer>-write-core` on the two layer specialists |
| `mcpServers` | Which MCP servers it gets | — |
| `hooks` | Lifecycle hooks scoped to this agent | — |
| `memory` | `user` / `project` / `local` — persistent cross-session memory | — |
| `background` | Force background. **Unset already means background by default** — see below | — |
| `effort` | `low` … `max`; overrides the session effort level | omitted by all but three agents; the dispatch row sets both dials; a pin is a minimum |
| `isolation` | `worktree` — runs in a throwaway git worktree | — |
| `color` | Display colour in the task list | — |
| `initialPrompt` | Only when the agent runs as the *main* session agent | — |

**`background` deserves a second look even though nothing here sets it.** Subagents run in
the background by default, and a background subagent keeps every MCP tool but **only these
built-ins**: `Read`, `Grep`, `Glob`, `Bash`, `PowerShell`, `Edit`, `Write`, `NotebookEdit`,
`WebFetch`, `WebSearch`, `TodoWrite`, `Skill`, `ToolSearch`, `EnterWorktree`, `ExitWorktree`,
`Monitor`, `TaskStop`, `SendMessage`, `Artifact`. Anything else in a `tools:` list is
**stripped at runtime with no error**. (`Agent` is exempt from this filter and survives
anywhere, up to the nesting depth limit.) A second, narrower filter runs on *every* subagent
foreground or background, removing `AskUserQuestion`, `EndConversation`, `EnterPlanMode`,
`ExitPlanMode`, `ScheduleWakeup`, `TaskOutput`, `WaitForMcpServers` and `Workflow` even when
they are listed. Every list in this directory has been checked against both and is clean.
But a tool you add later may not be.

**Appearing in that list is not proof the tool resolves.** `TodoWrite` is in it and is
disabled by default. Spawn the agent. See [`../README.md`](../README.md), check 2b.

## An unfilled placeholder is not an error

Every `<placeholder>` in these files is filled in by a human. **The harness does not
check that you did.** Verified by execution on `2.1.226`, one field at a time. The three
failure modes are all different, and not one of them is *the file is rejected*:

| Left unfilled | What the harness does | When you find out |
|---|---|---|
| `tools: … <memory-read-tools>` | **strips the name at launch, silently** — exactly like a wrong `mcp__` prefix. The agent launches and runs | never, unless you ask the agent to list its own tools |
| `model: <a-model-placeholder>` (none ships now) | **registers fine**, then dies on dispatch: *"There's an issue with the selected model (…)"*, naming the placeholder | first dispatch |
| `name: <layer>-specialist` | **registers and cannot be dispatched** — *"Agent type `<layer>-specialist` not found. Available agents: `<layer>-specialist`, …"*, refusing the name it is printing | first dispatch |

**The first row is the dangerous one, and it is the row these templates lean on hardest.**
`repo-reviewer` declares roughly twenty tools. Dispatched straight from the template on a
plugin install, it launched with **seven** — every `mcp__serena__*` name gone, both
`<…-read-tools>` gone, no error and no degraded-mode notice. Its own body opens by calling
Serena mandatory. It reviewed the diff text alone and returned a verdict in the normal
shape. `context-gatherer`, `map-reviewer`, `planner` and `release-reviewer` strip the same
way. The other two rows are loud by comparison: they fail on first dispatch, and they name
the placeholder while doing it.

So **fill every placeholder before you dispatch anything** — and use
[`../README.md`](../README.md) check 10, the one grep that catches all three rows.
Deleting a `<memory-read-tools>` is no longer the right move for anybody: a memory
server is required, `install.sh` gates on one, and the installer offers the tool names
pre-filled rather than making Enter mean *remove the grant*. **The three tracker blanks are
the ones still legitimately deleted, and none is a question** — the installer fills or
deletes all three from the adapter you picked, because the adapter is what decides the answer:

| Adapter | `<tracker-read-tools>` | `<tracker-shell-tools>` | `<tracker-write-tools>` |
|---|---|---|---|
| GitHub (`gh`) | deleted — it registers no MCP server | `Bash` | deleted — `gh` writes through `<tracker-shell-tools>` |
| GitLab (the shape, `glab`) | deleted — same | `Bash` | deleted — same |
| Jira | its MCP tool names | deleted — it needs no shell | deleted — `@poster` hands the approved text back to you |
| Local markdown | deleted — `Read`/`Glob` **are** the tracker | deleted — same | `Edit` — the ticket files are the tracker |

`<tracker-shell-tools>` exists for the agents that declare `<tracker-read-tools>` but grant
no `Bash` of their own: `ticket-analyzer`, `project-surveyor` and `poster`. On a CLI adapter they were
the ones the delete actually disabled — and `ticket-analyzer` is the first agent
`/start-ticket` dispatches, so the whole pipeline halted on its first line. All three carry
the tokens side by side. `ticket-analyzer` and `project-surveyor` use the tracker read/list
only: `project-surveyor` lists open issues, and its `handoffs-only.sh` hook keeps its one
`Write` inside the handoff folder. `poster` is the one that writes: on a CLI adapter it posts
through the shell, on local-markdown it edits the ticket files with `Edit`
(`<tracker-write-tools>`), and on an MCP adapter it has no write tool, so it hands the
approved text back for you to post. The other templates carrying `<tracker-read-tools>`
grant `Bash` in the same line and never lost the route.

**And every body that calls a tool set mandatory now checks it has that set, and halts if
it does not.** This is the only defence here that does not depend on someone running a
grep, and the only one that still holds when the next release renames a prefix. It is the
paragraph at the bottom of each `Code access protocol` block. The halt is deliberately
loud: an agent that produced a normal-shaped verdict without its tools is worse than one
that produced nothing, because nothing downstream can tell the two apart.

**A skill behaves the opposite way on `name:`.** There the *directory* is authoritative and
`name:` is a display label, so three installed copies of `engineering-standards` all
shipping `name: <layer>-engineering-standards` each loaded correctly under their own
directory name. Same placeholder, opposite consequence:
[`../skills/README.md`](../skills/README.md).

## Conventions used across these templates

- **Scope tools tightly.** An analyzer gets read-only tracker tools. A reviewer gets read
  + test-run but no edit. Least privilege makes agents cheap *and* safe.
- **Least privilege has a floor, and the floor is one tool.** You cannot scope an agent to
  zero: Claude Code **refuses to launch** one whose `tools` list resolves to nothing
  (v2.1.226: *"would be spawned with zero tools — refusing"*), and omitting `tools` does the
  opposite: it inherits **everything**, MCP servers included. So `tools: []` is not "no
  tools", it is one of those two failures depending on your version.
- **For an agent that must only weigh, never fetch, the floor is a test, not a tool name.**
  Take the **one tool in the background subset above that gathers no evidence** — cannot
  read, fetch, write or execute — and pair it with `maxTurns: 1`, so that no tool result can
  be acted on whatever ends up in the pool. **Today that tool is `TaskStop`**, and it is the
  only candidate: everything else in the subset reads, fetches, writes to disk, publishes, or
  reaches another session. Run the test again after a release rather than trusting this
  sentence: the previous answer stopped resolving without a single file in this directory
  changing. `pitch-judge` and `decision-steward` are the worked examples. That is also why
  their prose says *gathers no evidence* rather than *has no tools*.
- **Pin by family alias, or not at all.** The `model` field accepts an alias, a full id, or
  `inherit`, and **defaults to `inherit`**. These templates leave it off, except
  `ticket-analyzer`, `repo-gatherer` and `serena-lookup`, which pin `haiku`. A pipeline
  agent's cost and judgement still do not swing with the session's model, because **every
  dispatch sets `model` and `effort` itself**, from the tier's row of the ladder in
  [`../skills/dispatch-weight`](../skills/dispatch-weight/SKILL.md) — a dispatch-time value
  overrides the frontmatter. A pin that stays is a **minimum**: a tier can raise the agent
  above it, never below. Write a pin as a family alias (`haiku`, `sonnet`, `opus`), which
  resolves to the newest version; never a full id.
  **The layer specialists, in both forms,** pin nothing unless the repo's `CLAUDE.md` names
  a minimum per layer, because pinning is advice to a human who knows the agent and not advice
  a generator can follow. The slice variant inherits the argument along with everything else it
  does not override. Why, in full:
  [`../../docs/shared/11-adapting-to-your-stack.md`](../../docs/shared/11-adapting-to-your-stack.md).
- **`effort` is the second dial, and it is not the same dial as `model`.** `model` decides
  which mind runs the agent; `effort` decides how hard that mind works before it answers.
  **Effort comes from the dispatch row**, together with the model: every dispatch sets both,
  so an unstated effort never falls back to the session's choice. Frontmatter `effort` exists
  only on the three `haiku`-pinned agents, as `high` — `haiku` never runs below `high`.

  The test is **what happens to the answer**. Where the output is a judgement somebody acts on
  without re-deriving it — a plan, a verdict, a review, a diagnosis, a build/kill call — the
  cost of thinking too little is paid by everyone downstream, and nothing in the output reveals
  it: a thin verdict and a thorough one arrive in the same shape.

  **No agent pins `xhigh`.** The `critical` tier reaches it per dispatch, and a `critical`
  dispatch always asks the user first. Each pipeline role has a starting tier, listed once in
  `dispatch-weight`; a plan or the user can move it.

  **The layer specialists are unpinned, so the tier supplies both dials.** One layer is
  mechanical and the next is design-heavy, and which is which is a fact about your chain that
  a template cannot know. Where you know, state a minimum per layer — a pin is a minimum —
  and `slice-layer-specialist` inherits it from its base, because slice mode changes where an
  agent works and not how hard its layer has to think.
- **An agent that dispatches another agent needs `Agent` in its `tools` list.** Nesting is
  on by default (three layers below the main conversation), but an explicit allowlist still
  wins: leave `Agent` out and the dispatch simply cannot happen. No agent shipped here
  dispatches another: the session fans out — one gatherer or reviewer per repo, in one
  message — and runs the stitch or the judge after them.
- **Read/write handoffs, not chat.** Every pipeline agent's first action is to list and
  read the relevant prior handoff files under
  `<workspace>/.claude/handoffs/<TICKET-ID>/`. Its last action is to write its own.
- **State what the agent must NOT do.** "Comments only, never edits code." "Design only,
  never writes to memory." These negative constraints are as important as the positive
  steps.
- **Replace `<memory-read-tools>` / `<memory-write-tools>` / `<tracker-read-tools>` / `<tracker-write-tools>`** with
  your actual MCP tool names. Left in place they are stripped at launch without a word —
  see above. **Serena is not a placeholder**, see below.
  - **`<tracker-shell-tools>` is not MCP tool names.** It is the shell an agent needs when
    the tracker adapter is a CLI, and its only two answers are `Bash` and deleted — see the
    adapter table above.
  - **`<tracker-write-tools>` is not MCP tool names either.** It is what `poster` writes
    with: `Edit` on local-markdown, deleted on every other adapter — see the adapter table
    above.
  - **For Forgetful the answer is the wrapper trio**, and it is the same answer for read
    and for write: `mcp__forgetful__execute_forgetful_tool`,
    `mcp__forgetful__discover_forgetful_tools`, `mcp__forgetful__how_to_use_forgetful_tool`.
    Every operation dispatches through `execute_forgetful_tool(tool_name, arguments)` —
    see [`../skills/memory-schema/forgetful.SKILL.md`](../skills/memory-schema/forgetful.SKILL.md).
  - **`query_memory` is not a tool name.** This bullet used to give it as the example, and
    it is a `tool_name` *argument* to `execute_forgetful_tool`, not an MCP tool. Anyone who
    copied it typed a name that does not resolve — and per the row above, an unresolvable
    name in a `tools:` list is stripped at launch with no error. This file documented that
    trap two paragraphs earlier and then walked into it.
  - A `tools:` entry may also name a **whole server**: `mcp__forgetful` (or
    `mcp__forgetful__*`) grants every tool it exposes. Verified against the Claude Code
    subagent docs at **v2.1.251**; the docs do not say which version introduced it, so the
    explicit names remain the safer default.
- **Memory writes have one holder.** Durable knowledge reaches memory through a command with
  a human APPROVE step, because a conclusion drawn in conversation deserves a second reader.
  `memory-writer` is the only holder of `<memory-write-tools>`: it writes only text you
  approved word for word, so your approval is the second reader. That is why the token
  appears on that one file and nowhere else. Widening it is a decision, not a copy-paste —
  say what makes the write self-evident without your approval.
- **The read/write split is a charter, and against some servers that is all it is.**
  Forgetful has no per-operation tools: reads and writes both dispatch through
  `execute_forgetful_tool`, so an agent granted memory *read* is thereby granted memory
  *write*. Wherever an agent says it is read-only on memory "by charter **and by tool
  grant**", only the charter half survives on a wrapper-trio server. The instruction still binds the agent; the frontmatter does not
  enforce it. `install.sh` says so out loud when it detects Forgetful, rather than shipping
  a split the recommended server cannot honour. If you run a memory server that *does*
  expose separate read and write tools, fill the two placeholders differently and the
  grant enforces the split for real.
- **The write's *discipline* lives in a skill; the write's *permission* cannot.** `memory-writer`
  loads [`memory-schema`](../skills/memory-schema/SKILL.md) before writing, so call shape, caps
  and tagging are stated once and the agent cannot drift from them. But a skill preloads
  **content, not capability** — the `skills` field in the table above adds instructions, never
  tools. An agent with the skill and without `<memory-write-tools>` reads the correct call
  shape and then silently cannot make the call, which is the same quiet failure as any other
  stripped tool name. Both are needed, and they are not substitutes.
- **Every dispatch states a persona — who this agent is for this task.** A bare
  `general-purpose` with no role named is not a dispatch, it is a guess, and nothing in the
  handoff it returns reveals which one you got. The question *"what persona?"* has **three
  answers, in this order**:
  1. **A typed template in this directory fits — dispatch that.** Prefer the typed agent over
     a role you write from scratch; it already carries its tool scope, its model, its effort
     and its negative constraints.
  2. **None fits and the role will recur across flows — add one here**, and it becomes
     answer 1 for everyone after you.
  3. **None fits and it will not recur — state the role in one line AND name the skill that
     supplies its discipline.** That pair *is* the persona; no template is written for it.
     This is the answer for a one-off search dispatch: the role line plus
     [`../skills/research`](../skills/research/SKILL.md) types it completely, which is why
     the flows that fire search subagents name that skill and why no `research` agent exists
     in this directory to be preferred over it. For implementation work with no specialist,
     answer 3 is the fallback dispatch in
     [`../skills/dispatch-weight`](../skills/dispatch-weight/SKILL.md): the role line plus the
     `tdd` skill, and like every dispatch it carries its tier, the model and effort of that
     tier's row, and the `Dispatched:` line.
- **A call you expect to run long carries an explicit timeout and, in the same breath, what
  you expect *this call* to take.** Both together — a timeout with no expectation gives you
  nothing to judge the wait against, and an expectation with no timeout is a wish. **The duty
  attaches where the wait is real**: any call you expect to exceed the tool's default
  timeout — a suite, a build, an installer, a fetch across the network. Quick calls are
  deliberately untouched, because a rule that fires on `ls` is a rule nobody keeps and a
  guardrail nobody keeps is worse than none. The tool is **already bounded**: it has a default
  timeout and a maximum, both properties of the harness version, so read them off the tool
  rather than from any sentence here. What is unbounded is the *unexplained long hold* — a
  call asking for materially more than the default while saying nothing about why.
  **Only the main session runs work in the background**, decided before it launches the run
  and not after the run appears to hang. A subagent cannot count on being woken once its
  turn ends, so it never backgrounds work it needs to see finish. When the remaining run
  fits under the tool's maximum, the subagent waits in the foreground: one bounded call that
  loops on the completion condition, with an explicit timeout and a stated expectation.
  When it does not fit, the subagent splits the run; when it cannot be split, it saves its
  work to its handoff and hands the run back to its parent with the exact command, its
  expectation and the follow-on step. A parent that is itself a subagent applies the same
  rule, up to the main session.
  **A run of unknown length runs in the foreground at the tool's maximum.** If the tool stops
  it, part of it can still be running — on Windows the timeout kills Git Bash's launcher
  shim, not the shell behind it. Find what is left by its command line, not by the PID you
  started, stop the whole tree (`taskkill /T /F` on Windows), check that nothing is left,
  and name what you stopped in the hand-back. This is the one kill the
  [no-kill rule](../hooks/README.md#do-not-kill-a-slow-run-on-windows) leaves you: the run
  is already stopped, and what you remove is its orphans.
  **Stating an expectation is not writing a runtime into a doc.** The estimate is yours, for
  this one call, and it dies when the call returns. A second-count written into prose is the
  opposite thing and stays refused: a runtime is a property of the machine that measured it,
  so what a doc records is the command, not the number — see
  [`../hooks/README.md`](../hooks/README.md), which is not contradicted by this bullet.
- **Report an overrun at three times the stated expectation, or ten minutes, whichever comes
  first.** A ratio with a floor: the ratio scales with the job, the floor catches the call
  you expected to be instant. Check spawned work at each multiple of its stated expectation —
  the harness notifies you on completion and never on silence. That check binds whoever
  holds the turn: the main session for its background work, the dispatcher for a subagent.
  The Agent tool takes no timeout, so a dispatch states its expectation in the prompt.
  **Nothing in this repo enforces the check** — no hook sees a backgrounded call, and no
  hook fires on the passage of time. Never a per-script
  second-count; the trigger is measured against your own estimate, so it survives a faster
  machine and a slower suite without being rewritten.
  **The required response is report-and-stop**: say what you expected, what has actually
  elapsed, and what you are doing about it. Never wait it out, and never re-run it unchanged.
  Report-and-stop is also literal about the process — on Windows, do not kill the slow run:
  [`../hooks/README.md#do-not-kill-a-slow-run-on-windows`](../hooks/README.md#do-not-kill-a-slow-run-on-windows).

### Dispatch tier

Every dispatch of every agent here carries a **tier** from the six-row ladder in
[`../skills/dispatch-weight`](../skills/dispatch-weight/SKILL.md), and sets `model` and
`effort` from that one row. An agent's own pin is a minimum under it, never a ceiling. A
subagent cannot ask the user anything, so where a tier needs approval — `deep`, `critical`,
a repeat, or anything above the tier approved at the plan gate — the agent writes a
`needs-user:` field in its handoff and the orchestrating session asks. An agent that edits
code, tests or runs a plan copies the prompt's `Dispatched:` line as its handoff's first
line, so the tier that actually ran is on record.

## Serena is mandatory, not preferred

The shared protocol — the reading rules, the three escapes, the tool-list check with its
HALTED block, the "No active project" retry and the dispatch paragraph — lives once, in the
`code-access` skill. Every agent that declares Serena tools preloads it with
`skills: [code-access]` in its frontmatter, and names `` `code-access` `` once in its body,
which is how the installer knows to install the skill beside the agent. Each agent's own
**Code access protocol** section keeps only what is specific to its job: its halt check tool,
its halt destination, and any extra write or evidence rule. **Do not strip the `skills:` line
or that pointer when you copy a file**, and do not treat `Read`/`Grep`/`Glob` in a `tools:`
list as permission to read code with them.

**A preloaded skill needs no `Skill` grant, and must not set `disable-model-invocation`.**
Observed on Claude Code 2.1.300: a skill listed in an agent's `skills:` is loaded into that
agent even when its `tools:` line has no `Skill`. A skill whose frontmatter sets
`disable-model-invocation: true` is **not** loaded, and nothing warns you — the agent runs
without it. So never add that flag to `code-access`.

The doctrine the protocol encodes:
[`../../docs/shared/04-serena.md`](../../docs/shared/04-serena.md).

### Tool-name prefix

The templates use `mcp__serena__<tool>`, which is a **literal, not a placeholder**. But a
plugin install registers as `mcp__plugin_serena_serena__` instead, and a name that doesn't
resolve leaves the agent silently with no code tools. It is the same silent strip an
unfilled `<memory-read-tools>` gets, and on a plugin install it takes **every** Serena
name at once. Check with `/mcp` and rewrite the prefix across the agent files before you
trust any of them:
[`../../docs/shared/03-setup.md`](../../docs/shared/03-setup.md#then-find-your-tool-prefix--this-bites).

If you get it wrong anyway, the halt rule above is what catches it.

### "No active project" is not a halt

That answer can come when more than one Serena project is registered, and it does not mean the
agent is missing its tools. The agent calls `activate_project` with the project for the repo
it is working in, retries the call once, and halts only if that fails. Every Serena agent
carries `mcp__serena__activate_project` for this.

## The set

| File | Role | solo | team |
|---|---|---|---|
| `ticket-analyzer.md` | tracker → structured brief (read-only) | ✓ | ✓ |
| `context-gatherer.md` | large memory + Serena sweep in a throwaway context; on a multi-repo ticket, stitch mode joins the per-repo briefs | ✓ | ✓ |
| `repo-gatherer.md` | **multi-repo tickets only** — one repo's sweep plus its `## Outbound edges`, one per repo in parallel (read-only) | | ✓ |
| `planner.md` | design + track allocation + branch (no memory writes, no code) | ✓ | ✓ |
| `layer-specialist.md` | **generated once per layer of your chain** by `/adapt-to-stack`, into that repo's own `.claude/agents/` — the implementer (Serena-only edits) | ✓ | ✓ |
| `slice-layer-specialist.md` | **decompose path only** — the slice-mode variant of the above, **generated once per layer** by the same flow; overrides five things and inherits the rest | ✓ | ✓ |
| `aligner.md` | cross-slice drift gate before any merge on the decompose path, and in chain mode the layer check before review on a one-slice ticket with two or more layers; ALIGNED or DRIFT FOUND (comments only) | ✓ | ✓ |
| `integrator.md` | **decompose path only** — collapses each repo's slice branches to one commit; stops on a real conflict | ✓ | ✓ |
| `integration-tester.md` | **decompose path only** — tests the combined behaviour no single slice proves; routes defects, never patches | ✓ | ✓ |
| `repo-reviewer.md` | per-repo review, one per touched repo in parallel (comments only) | ✓ | ✓ |
| `release-reviewer.md` | cross-repo judge: blast radius, reconciled FINAL verdict (comments only) | ✓ | ✓ |
| `fixer-planner.md` | QA bounce-back → root cause + fix plan; stops rather than guessing a cause | ✓ | ✓ |
| `test-planner.md` | criteria → an approved staging test plan; owns the produce-recipe loop (plans and drafts, never runs) | ✓ | ✓ |
| `tester.md` | runs the approved plan — calls the produce driver, reconciles, verdicts, confirms or corrects the recipe | ✓ | ✓ |
| `serena-lookup.md` | answers ONE code question through Serena — where is X, who calls Y — in 1-3 sentences and at most 15 `file:line` sites; an optional offload for long lookups (read-only) | ✓ | ✓ |
| `pitch-judge.md` | anonymised case file → an independent build/kill/park verdict (**gathers no evidence**) — for `/pitch` and `/adopt` | ✓ | |
| `project-surveyor.md` | **`/adopt` only** — a cold survey of a whole existing project → one survey brief: stack, layer chain, commands, how finished, failing seam checks, open issues (read-only; never recommends a verdict) | ✓ | |
| `map-reviewer.md` | final judge of a charted map, once, at close — Destination reached? criteria met? (comments only) | | ✓ |
| `decision-steward.md` | one grilling question on an unattended walk → an answer **plus a basis** (**gathers no evidence**) | ✓ | |
| `git-operator.md` | runs an exact list of git commands it is handed; pushes only where the allowlist and hook allow; never forces, resets or stashes | ✓ | ✓ |
| `memory-writer.md` | writes approved memory entries word for word through `memory-schema`; with no memory server it skips and says so | ✓ | ✓ |
| `poster.md` | posts an approved batch of tracker writes word for word; on a shared tracker it refuses a batch with no approval line | ✓ | ✓ |

The **solo** / **team** columns say which entrance needs each template. The ones that claim
a single column are dead weight without the flow that dispatches them: `pitch-judge` by the
[`pitch` and `adopt` skills](../skills/README.md), `project-surveyor` by `adopt`, `decision-steward` by
[`/feeling-lucky`](../commands/feeling-lucky.md), and `map-reviewer` by
[`/resume-massive`](../commands/README.md). That last one is team-only
([03-massive-tickets.md](../../docs/team/03-massive-tickets.md)), so a solo builder charting
an existing repo with `/charting` closes the map without it.

`pitch-judge` and `decision-steward` are the two that read no handoff file and touch no
code. The floor rule above is written for them. Each file argues its own starvation in its
own terms; do not widen either `tools` list on the way past.

`test-planner` and `tester` take **no stack facts from their own bodies**. Both read the
`## Testing seams` section of the repo's `CLAUDE.md` — environment, recipe key, flow source,
produce driver, verify store, propagation — and halt naming the missing line if it is absent
or still bracketed. This is the same split the layer chain already uses: the template holds
the method, one declaration holds the nouns
([`../claude-md/repo.CLAUDE.md`](../claude-md/repo.CLAUDE.md)). Filling in those six lines is
what installing `/test-ticket` means; copying the two agent files alone installs nothing.

**The four decompose-path agents are now complete.** `/adapt-to-stack` generates the
`slice-*` specialists whichever path you take; copy the other three only if you use this one
([docs/shared/09](../../docs/shared/09-decompose-path.md)). On the sequential chain none of
the four run, because the orchestrator dispatches them only when the planner set
`slice-count > 1`. In order: the `slice-*` specialists build one at a time, each on its own
branch, `aligner` gates for drift, `integrator` collapses each repo to one commit,
`integration-tester` covers what no single slice proves.

**Two of the four are load-bearing on each other, and the coupling is deliberate.** `aligner`
writes a verdict of exactly `ALIGNED` or `DRIFT FOUND`; `integrator` refuses to run on
anything else — **including on a missing file**, because a gate that never ran and a gate that
passed must not resolve the same way. Change that one word in either file and you have
silently disabled the only check standing between the slice branches and a squashed commit.

`slice-layer-specialist` is the slice-mode sibling of `layer-specialist`, and
`/adapt-to-stack` **generates it too** — one per layer, into the repo's own `.claude/agents/`,
beside the base file it overrides
([`../skills/adapt-to-stack/SKILL.md`](../skills/adapt-to-stack/SKILL.md)). It overrides five
things and inherits the rest, so it stays short: anything restated in it is a second copy of
the base and drifts the first time the base is edited.
