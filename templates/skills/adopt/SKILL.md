---
name: adopt
description: >-
  Take over a project that already exists but was not built through the solo path — a
  folder, a repo, or a prototype — and come out with a verdict and an entry point. Serena
  first, a cold survey of the code, gate questions asked one at a time, the same hard kills
  and anonymised judge as the kill gate, then the project enters at /pitch, charting or
  cutting, with the map seeded and the setup done. Use when the user says "I have a
  prototype" / "continue this project" / "take over this repo" / "I already started building
  this". NOT for a raw idea with no folder (that is /pitch), NOT for one feature on a product
  already past the seam (that is /add-feature), and NOT for a ticket someone wrote (that is
  /start-ticket).
---

# Adopt — the code is evidence, not a reason

The folder exists. That is a fact about the past, not an argument for the future.

This is **adoption**: the solo path's way in for a project that started somewhere else. It
answers two questions in order — *is this worth continuing?* and *where does it enter?* — and
ends in a **verdict**, **build**, **kill** or **park**, plus, on build, an **entry point**.
It scaffolds nothing. Code exists.

> The stage is **adoption**. The skill is **`/adopt`**. The output is a **verdict** plus an
> **entry point**. Never merged.

What it is for, and where it sits on the path, is
[09-adoption.md](../../../docs/solo/09-adoption.md). Where the path ends is
[the seam](../../../docs/solo/01-the-solo-path.md#the-seam--where-the-solo-path-stops).

## Step 0 — orchestrator mode
Load the `orchestrator-mode` skill before anything else. It holds for this whole run.
Inline in this flow: the tells and their gate reads, the ideas-file read, registering and starting the Serena server, reading the survey brief and the search reports, the gate questions, the case for killing and your verdict, the park-trigger ask and test, the case file, the repo owner and name ask, the allowlist questions, the first-commit gate reads and path list, the closed-map read, the memory and handover asks, the poster-batch, memory-entry, ideas-file-entry and commit-message drafts, the batch gates, the read-back of a hand-posted batch, a ticket's comments before a draft, the `State:` line on a local `map.md`, the report print, the handoff folder, the checkpoint line.
Dispatched in this flow: the survey → @project-surveyor, searches → the research agents the `research` skill describes, the verdict → @pitch-judge, code questions → @serena-lookup, the ideas-file entry and the built line → general-purpose (a light writer), their review → general-purpose (read-only), the allowlist line → general-purpose (a light writer), `CLAUDE.md` → general-purpose (the no-specialist fallback in `dispatch-weight`), specialists → general-purpose running the `adapt-to-stack` skill, seam checks → the seam checker (general-purpose, defined in step 8 of the `bootstrap` skill), tracker writes → @poster, memory writes → @memory-writer, the session's own git changes → @git-operator (pipeline agents keep the git their charters give them). Anything not listed inline is a dispatch.

## Which run is this?

**Read the tells first.** Nothing records where adoption stopped; you re-derive it. On every
run, **this run's handoff folder** is `<workspace>/.claude/handoffs/adopt-<project>/`: every
batch, draft and report goes in it.

| You find | This run is | Do |
|---|---|---|
| No map carrying an `Adopted:` line for this folder | **the first run** | everything below, from *Before the first question* |
| A map labelled `<LABEL-PREFIX>:map`, **open**, its Notes carrying `Adopted:` | charting is not finished, or the map batch stopped part-way | where `poster.md` in this run's handoff folder still lists items under its last `## Unposted`, check the tracker for each, post the missing ones ([every tracker write is a batch](#every-tracker-write-is-a-batch)) and read the tells again. Otherwise point at `/charting` with that map's id, and stop |
| That map **closed as abandoned**, `Adopted:` in its Notes | the project was dropped | nothing. Say the map was abandoned, so there is no setup, and stop |
| That map **closed as done**, `Adopted:` in its Notes, **no setup commit**, and no *Run /cut-backlog (fresh session)* task, open or closed — whatever `CLAUDE.md` holds | **the setup run** | only [Setup](#setup--no-scaffolding), then the handover |
| That map closed, `Adopted:`, a setup commit, and no *Run /cut-backlog (fresh session)* task, open or closed | the handover never posted | only the handover, at the end of [Setup](#setup--no-scaffolding) |
| That map closed, `Adopted:`, and an **open** *Run /cut-backlog (fresh session)* task | adoption is finished | nothing. Point at `/cut-backlog`, and stop |
| That map closed, `Adopted:`, and that task **closed** | adoption is finished and the backlog is cut | nothing. Point at `/start-ticket` for a work unit or `/add-feature` for a new feature, and stop |

**A setup commit** is one whose subject starts `chore(adopt): set up`
(`git log --oneline --grep='^chore(adopt): set up'`). Look the task up by its exact title, open
and closed, through the tracker adapter. On a local-markdown tracker the map is
`tickets/<effort-slug>/map.md`, closed as done when its line 1 reads
`State: closed — done, <date>` and as abandoned when it reads `— abandoned`. On a hosted one the
closing comment says which. After the abandoned row, *closed* in the table means closed as done.

The `Adopted:` line is a fact about **origin**, not a stored stage.

## Before the first question

Three things, in this order.

**1. Read the ideas file.** Exactly as [`/pitch`](../pitch/SKILL.md) does: the path the user
already gave, or ask once. The project may already be in there, and the same table applies —
killed raises the burden, parked checks the trigger, built points at the repo. A prototype is
often an idea that never went through the gate, so **unjudged** is the common case.

**2. Index the folder in Serena.** Register the project and start its server
(`serena-up`) before anything reads code — plumbing the session runs (`check-code`); an agent
never starts a server. If Serena does not index the language — GDScript
is the usual one — that is code-access escape 1, *language not indexed*, and the survey
names it in its brief. **There is no other grep fallback.**

**3. Dispatch `@project-surveyor` cold**, at tier `standard`, with model and effort set
explicitly from that row of the `dispatch-weight` ladder. State its role in one line as you dispatch: *a
surveyor reading this folder for what it is, with no stake in what it becomes.* Give it the
folder and nothing about how the user feels about the project. It writes the **survey brief**
to `<workspace>/.claude/handoffs/adopt-<project>/survey.md` — named after the project,
because no ticket exists yet. Its sections are fixed: Stack · Likely layer chain ·
Build/test/run commands as found · How finished (stub / prototype / shipped) · Seam gaps
(which of the eight checks fail) · Open issues on the tracker (number, title, looks like a
decision or work) · Escapes used. The template is
[`project-surveyor.md`](../../agents/project-surveyor.md).

**The interview carries on while it reads, so you own checking on it** — at each multiple of
the expectation you stated when you dispatched. A survey that never came back is not a brief
that found nothing. The entry point is read off it. The same duty covers the searches below:
**write no verdict until the survey and every search that arms a kill are in**, unless a hard
kill has already fired. One that died, or is far over with no file to show, goes to the user:
send it again (a repeat, so it asks first) or wait.

## The gate questions

**One at a time. Wait for each answer.** Post the whole numbered list first, then ask in the
[`grilling`](../grilling/SKILL.md) rhythm and its question format. Do not answer any of the
human-owned ones yourself.

| # | Question | Who answers | Waits for |
|---|---|---|---|
| 0 | **What does this project's value rest on?** — novelty, execution, or the building itself | human | nothing. Asked first |
| 1 | **What did the prototype actually teach you?** | human | nothing |
| 2 | **What is the destination, and who is it for?** — *"polished, on the Play Store, for me and my kids"* | human | nothing |
| 3 | **What is the hard part now?** | human names it; a cold `/research` subagent checks whether anyone has solved it | the survey's *How finished* and *Seam gaps* sharpen it |
| 4 | **What does it cost you if you never finish?** | human | nothing |
| 5 | **Bring these onto the map?** — the open tracker issues the survey flagged as decisions, listed by number and title | human | **the survey** |

**Questions that need survey facts wait for the survey.** The others do not, and asking
them while it reads is what keeps the gate inside an hour.

**On question 1, push once, properly.** *"It seems nice"* is a feeling, not evidence. Ask what
it showed that they did not know before they built it. Then ask for the next version that
would teach them the next thing — **the first version from here**. That sentence goes on the
map's Notes, and cutting cuts from it.

**Question 2 replaces the kill gate's "who is it for".** "Just me" is a complete answer. The
destination is where the user wants the product to end up; the map's own destination stays
the solo path's, the seam.

**Question 3's hard part has often moved** — from *can I build it* to the store, the polish,
the devices. Brief the `/research` subagent with the question, the class-appropriate brief
from [`/pitch`](../pitch/SKILL.md#question-zero-governs-everything-after-it), and nothing
else. Same rule for **novelty**: dispatch a second cold `/research` subagent right after
question zero, on *does this already exist, and is it good?* — kill 2 needs its evidence.
Both run at tier `standard`, with model and effort set explicitly from that ladder row.
State each one's role in one line as you dispatch; that line plus the named skill is the
whole persona. Each writes its findings to a file in this run's handoff folder:
`search-exists.md` for the existence search, `search-hard-part.md` for question 3.

**Question 4 informs and never kills.** It is the question this gate weighs against sunk
cost, below.

## Sunk cost — the bias this gate exists to fight

**Hours already spent are not evidence that more hours are worth spending.** The kill gate
fights enthusiasm; adoption fights that, plus the weight of a folder the user built.

- **Do not count the work done as a reason to continue.** Not in your case, not in your
  verdict, not in the case file.
- **Question 4 is the honest version of the pull.** What never finishing costs them going
  forward is a fact about the future. What starting cost them is not.
- **Strip it from the case file.** *"Three months in"*, *"most of it already works"*, *"it would
  be a shame"* — none of it reaches the judge.

The code still counts — as **evidence of what the project is**, through the survey brief. A
working prototype that taught something is a strong case. A big one that taught nothing is
not, however big.

## Question zero governs the kills

Asked first, before the survey returns and before any search, for the reason `/pitch` gives:
classify afterwards and a novelty project quietly becomes an execution one the moment
something similar turns up. The arming table is `/pitch`'s, unchanged.

| Class | Armed |
|---|---|
| **Novelty** | all three |
| **Execution** | 1 and 3 |
| **The building itself** | 1 only |

## The hard kills

Applied **mechanically** — not weighed, not scored, never balanced against how much the user
wants to finish.

| # | Hard kill | Fires when | Armed for |
|---|---|---|---|
| 1 | **The prototype taught nothing, and no first version can be named** | after real pushback on question 1, they cannot say what it showed them *and* cannot name the next version that would teach them whether this works | every class |
| 2 | **It already exists and it is good** | the claim was novelty, and the existence search found the thing, and it is good | novelty only |
| 3 | **The hard part is the whole project** | the unknown *is* the project, nobody has solved it, and there is no cheap way to find out | novelty, execution |

**When one fires, say so plainly and stop weighing.** Record it and go to the verdict. A
hard kill that has fired cannot be un-fired — by you, by the user, or by the judge.

> **"The stack cannot reach the destination" is not a kill.** A Flutter prototype that has to
> become a console game is a project with a stack decision still open. It enters at
> **charting**, with the *Name the stack* ticket left **open**. A rebuild is charting, not a
> route around it.

## The open issues

Question 5 is one question, not one per issue. List the issues the survey flagged as
decisions, by number and title, and ask which to bring.

| Answer | What you do |
|---|---|
| **Brought** | each becomes a ticket on the map, typed as charting types it, its body linking the original. A brought decision is an open decision, so the route is charting |
| **Not brought** | leave it untouched. No comment, no label, no close |

**The issues you leave alone confuse no tell.** They lack the `From map #N` line, so cutting
and the past-the-seam tell never count them as work units. Issues the survey called *work*
are not asked about: cutting cuts its own units from the first version.

## The verdict

The **order of operations is `/pitch`'s**, and so is the reveal: write **the case for
killing**, every time; commit to **your** verdict in writing; only then ask for the user's.

**A fired hard kill skips the judge**, as in `/pitch`. Where one has fired before the judge is
dispatched, write the case for killing, say **KILL** and which kill fired, and go straight to
the ideas-file entry: ask for no verdict, build no case file, dispatch no judge, and do not
wait for a survey or a search still running.

**A park needs its trigger before the judge.** Where your verdict or the user's is park, ask
for the trigger now, by
[`/pitch`'s trigger test](../pitch/SKILL.md#park-requires-a-trigger); the case file carries the
answer.

**Then dispatch [`@pitch-judge`](../../agents/pitch-judge.md)** — the same anonymised third
party, once, automatically, never on demand, unless a hard kill has already fired, at tier
`heavy` (model and effort from that ladder row). It weighs a case file and gathers nothing, which
fits adoption unchanged. Build the case file exactly as `/pitch` describes, with these
sections in place of its question answers and search reports:

```markdown
## The project
<one paragraph — what it is, where it wants to end up, who it is for>

## Class
<novelty | execution | the building itself>

## The questions, answered
1. What the prototype taught — <the settled answer>
   The first version from here — <the settled answer>
2. The destination — <the settled answer>
4. What it costs if never finished — <the settled answer>

## Survey report: what the folder holds
<the brief's Stack, How finished and Seam gaps sections, verbatim>

## Search report: what is the hard part?
<the subagent's findings, verbatim>

## Search report: does it already exist?          ← novelty only
<the subagent's findings, verbatim>

## Verdict 1
## Verdict 2

## Park trigger          ← only when Verdict 1 or Verdict 2 is park
<the trigger as named, or: none named>
```

Every `/pitch` rule for building it holds: **no dialogue, no attribution, verbatim reports,
randomise which verdict is 1** — plus one more: **no sunk cost**. Nothing that says how long
it took or how much exists. The survey sections still go in verbatim: the surveyor reports no
size, age or effort figure.

**Resolve it by `/pitch`'s table**, in its order: any hard kill → kill; agreement → that
verdict unless the judge dissents to kill; disagreement → the judge breaks the tie. A park then
needs **a trigger, a thing that ends** — ask now if nobody has; no trigger means kill.

**You draft every ideas-file entry here — kill, park, unjudged, built — and you do not write
the file.** The ideas file is a record with history, so changing it is a file edit, not your own
state. Draft the exact entry inline, then dispatch general-purpose at tier `light`, persona
*a careful writer changing one ideas-file entry and nothing else*,
`tdd: not applicable — prose`. Its Limits: write only the ideas file; where this project has an
**unjudged** or **parked** entry, replace that one entry (quote it in the brief) with yours,
otherwise append yours, creating the file if there is none; change no other line; run no git.
Its review is a second general-purpose agent at `light`, read-only: it reads the entry against
your draft and confirms that no other line changed. The survey brief's path is scratch space
that may be wiped, so an entry that names it still writes its reason out in full.

## The three entry points

On **build**, the survey brief and the answers decide where the project enters. Fog decides,
never size.

| Entry point | When | What you do |
|---|---|---|
| **Back to `/pitch`** | nothing in the folder shows the idea works yet — it is still an idea | no map, no repo, no setup. Draft the ideas-file entry as **unjudged**, naming the folder and the survey brief. The folder becomes the gate's reference material, not its repo |
| **Charting** | the destination is clear and the route is foggy — or the stack cannot reach it | [seed the map](#the-map) with the decisions the code already made as **closed** tickets, and the fog open. Setup waits until the map clears |
| **Cutting** | destination and route both clear | seed the map, **close it at once**, then run [setup](#setup--no-scaffolding) straight after the verdict |

**Cutting still gets a map.** `/cut-backlog` needs a closed map and the first-version sentence
in its Notes. A map closed the hour it opened is the cheap way to give it both.

**Cutting is only clear when both tail tickets close from the code**: the stack and chain read
off the survey; the Serena verdict, which is **yes** unless the survey's `## Escapes used` names
escape 1 for the main language; and build, run and test commands the survey found **written
down**, none of them `not found`. The test gate is that test command. Either ticket left open is
fog, and the route is charting.

## Every tracker write is a batch

**You post nothing: @poster does, from a batch you draft** (`orchestrator-mode`, Where work
goes) into this run's handoff folder, writing the file anew each time so no older `approved:`
line carries over. One item per write — its intent, its target and its exact text — creators
first, so every `#{key}` names an earlier item. This flow has three batches: the repo, the map
and the handover.

**Show every batch, every item exactly as it will post, and ask.** On a yes, add the line
`approved: yes — <who/when>` to the file, then dispatch @poster at tier `light`, with the file's
path and its folder. On `done`, go on.

- **If the poster returns `blocked`** (on an MCP tracker the hook refuses the write), show the
  user the reason and the items under the last `## Unposted` of `poster.md`, to post by hand in
  file order. A `#{<name>}` still there takes the id `poster.md` lists for it, or that of the
  ticket they have just made for it, and they give you the new ids — for the repo batch, the
  new repo's url. **Once they say they pasted it, read the tracker back yourself** — a gate
  read, inline — for each item's text or state. All there → go on as after `done`. Otherwise
  say what is missing, make no further tracker write, and end with the `next-steps` block
  naming it. **Before drafting a comment for a ticket, read its comments** and leave out what is
  already there: an earlier hand-post can stop half-way.
- **If a batch fails part-way**, read `poster.md` in the batch's folder. Re-draft only the
  items under its last `## Unposted`, with the real ids in place of any placeholder whose
  creator posted. That is a new payload, shown again and asked again. Never send the same
  batch twice, and never change an item's text to get it through.
- **`partial` with nothing under `## Unposted`** means the stored text or state differs from
  what was sent. Where the only difference is that the map's `create map` item now shows its
  `edit body` text, that is the edit you asked for: check the `edit body` text against the
  tracker yourself and go on. Otherwise show the user its `stopped at:` line, make no further
  tracker write, and end with the `next-steps` block naming it.

**On a local-markdown tracker** there are no `label` items (the `Type:` line is the label), each
item names its file path, a `create ticket` path carries its number, one past the highest there
has ever been in that folder, and its text is the whole ticket file.

## Creating the repo — only if none exists

**Adoption creates nothing that exists.** A folder that is already a repo on the tracker keeps
its repo, its history and its issues.

A bare local folder, on a charting or cutting verdict, needs one. **Confirm the repo owner and
name with the user** — ask, do not announce. It is **its own batch, posted before anything
else**, `poster-batch-repo.md`, with one item: `create repo (private)`, whose text is the exact
command, `gh repo create <owner>/<name> --private` (on another tracker, the adapter's own
create-repo command). The command holds the repo name, `--private` and, if you want one,
`--description "<one line>"`, and nothing else. Where the adapter has no command that creates a
repo, as on local markdown, there is no such batch: the folder stays local unless the user
gives you the url of a repo they made.

Where the repo batch ran and no repo exists, write no `built` line: say the verdict is
**build**, that nothing records it yet and what failed, and end. `/adopt` runs again once that
is fixed.

## The folder's history

On a charting or cutting verdict, two things may be left before the map: a first commit for a
folder that has none, and the push of a new repo's history. A folder that already holds commits
and already had its `origin` needs neither: skip to [the map](#the-map).

1. **Not a git repo yet** (`git rev-parse --git-dir` fails) → dispatch @git-operator at tier
   `light` with the repo path, the one command `init` and this run's handoff folder.
2. **Read the branch** — `git branch --show-current`, a gate read; a repo with no commit has a
   branch name too.
3. **Ask [the allowlist questions](#the-allowlist-questions)**, where there is an `origin`, wired
   or about to be.
4. **No commits** (`git rev-parse --verify HEAD` fails) → the first commit takes **an explicit
   path list the user approves**. Read `git status --short -uall` (a gate read) and list every
   file it names, leaving out secrets (`.env`, key files), dependency and build-output folders,
   `.claude/` except `.claude/agents/` and `.claude/skills/`, `.serena/`, `.forgetful/`,
   `MEMORY.md`, and `CLAUDE.md` unless its allowlist answer was yes. Show the list and what you
   left out, ask, and take their changes. A folder may stand for its files only where every file
   the read names under it is going in. Draft the message, `chore(adopt): import <project> as
   found`, into `commit-msg-import.txt`. An empty approved list means no commit and no push.
5. **Dispatch @git-operator** at tier `light` with: the repo path; the expected starting branch,
   from step 2; whichever of these commands apply, in this order; the message file's path when
   it commits; this run's handoff folder; and that the repo's `CLAUDE.md` is allowed, when it is
   on the list.

| Command | When |
|---|---|
| `remote add origin <url>` | there is a repo url and no `origin` yet. First, because the staging hook looks the repo up by `origin` |
| `add <each approved path>`, then `commit -F <message file>` | the folder had no commits |
| `push -u origin <branch>` | the repo is new or had no commits, there is a commit to send, and the allowlist answers cover that branch |

No command applies → no dispatch. The hook and the allowlist decide whether the push goes
through. A refused or failed command does not stop adoption: report it verbatim, carry on to
the map, and name what stayed uncommitted or unpushed under *Yours now*.

### The allowlist questions

`~/.claude/repo-allowlist` holds one line per repo, found by its remote. Ask, show the exact
line you propose to add, and **wait**:

| Ask | Field |
|---|---|
| May I push branches of this repo? | `push` |
| Is this repo's `CLAUDE.md` its own — would a fresh clone need it? | `own-claude-md` |
| Only where the push answer is yes and the branch is `main`, `master` or `develop`: may that push land on it? Without a yes that push is blocked | `trunk-push` |

The line is `<remote-fragment> <push> <own-claude-md> [<trunk-push>]`, each answer `yes` or
`no`. The fragment is a piece of the url `origin` holds (`git config --get remote.origin.url`)
or is about to hold, specific enough to match this repo only, as in `github.com/<owner>/<name>`.

- Every answer *no* → no line: an unlisted repo is already blocked.
- A folder with no `origin`, and none coming, has nothing to key a line on: ask nothing, and
  every answer counts as *no*.
- A line for this repo already there → ask nothing.

**No yes on the line, no write.** After it, dispatch general-purpose at tier `light`, persona
*a careful writer appending one approved line and nothing else*, `tdd: not applicable — config`.
Its Limits: write only `~/.claude/repo-allowlist`; append exactly the line you showed and change
no other line; no git change, no memory write, no tracker write.

## The map

One issue labelled `<LABEL-PREFIX>:map`, shaped as [charting](../charting/SKILL.md#the-map)
shapes it. **It takes the next free issue number.** An adopted repo may already hold issues,
so it is rarely #1. Charting finds it by label, never by number.

| Section | What you write |
|---|---|
| **Destination** | Fixed on this path: *a backlog of work units on a scaffolded repo that passes the seam.* Charting never asks |
| **Notes** | What it is and who it is for, the class, the user's destination, **the first version from here**, and one line `Adopted: <survey brief path>` |
| **Decisions so far** | Generated, as charting generates it — from the closed children below |
| **Not yet specified** | Fog too vague to phrase as a question |
| **Out of scope** | Deployment, hosting, CI, release — the user's destination is the direction, not this map's end |

**The decisions the code already made become closed child tickets** — created, then closed at
once, each with a resolution comment that cites the survey's evidence. The stack is the
first: **Name the stack** closes from the code with the stack, the layer chain, the test gate
and the Serena verdict. **Write the bootstrap checks** closes with the commands as found, when
none reads `not found`. Either one the code cannot settle stays **open**, and that is the
charting route.

**Brought issues become open tickets on it**, linking their originals. **The hard part**, if
it is phrased sharply, becomes a `research` ticket, as it does on a pitch-born map.

**The whole map is one batch**, `poster-batch-map.md`
([every tracker write is a batch](#every-tracker-write-is-a-batch)). On a hosted tracker every
item names the repo, `<owner>/<name>`, in its target (on GitHub, `--repo <owner>/<name>`): the
poster may not be running inside the clone. The order:

1. `label` items, one creating each label the batch applies that the tracker does not have yet:
   `<LABEL-PREFIX>:map`, and `<LABEL-PREFIX>:<type>` for each child's type (check once; GitHub
   refuses a label that does not exist). Its text is the adapter's label-create command, written
   out (GitHub: `gh label create "<LABEL-PREFIX>:map" --repo <owner>/<name>`). Where the
   adapter's `label` verb has no create step (Jira, GitLab), the batch carries no such item;
2. `create map`, label `<LABEL-PREFIX>:map`, `key: map`;
3. `create ticket` for each child — decision ticket, brought issue, research ticket — parent
   `#{map}`, its type label, its own `key:`. The poster links it to the map, so there is no
   separate link item. Where both tail tickets stay open, then one `mark blocked` item: Write
   the bootstrap checks blocked by Name the stack, both named by their `#{<key>}`;
4. for each decision ticket the code settled: a comment carrying the resolution, citing the
   survey, then its own `close` item naming it as `#{<key>}`;
5. `edit body #{map}` — the whole body with `Decisions so far` filled, **after** the closes. Its
   gists link the children by their `#{<key>}`;
6. on the cutting route, the last item: `close #{map}`.

A close is always its own item, in the batch the user approves; no comment or body edit closes
a ticket, and a decision ticket has no pull request to close it.

**On a local-markdown tracker** the files are `tickets/<effort-slug>/map.md` and
`tickets/<effort-slug>/issues/NN-<slug>.md`, and there is no item 6: on the cutting route, once
the batch is in, write `State: closed — done, <date>` as line 1 of `map.md`, inline.

**Then draft the ideas file's built line**, pointing at the repo and naming the survey brief's
path; the same writer and reviewer as above. Write it once the repo exists, even where the map
batch did not post in full.

**On the cutting route the map is now closed**, with no handover task: setup runs next, in this
session. **On the charting route, leave it open and stop.** When charting closes a map whose
Notes carry `Adopted:`, it opens the task **Run /adopt (fresh session)** instead of
**Run /bootstrap (fresh session)**, and the next run of `/adopt` reads the tells and does only
the setup.

## Setup — no scaffolding

The bootstrap's steps **1, 3, 5, 6, 7 and 8**, run against code that already exists. Read
[`bootstrap`](../bootstrap/SKILL.md) for each step's mechanics; the differences are below.
**Step 2 does not run** — there is no stub to scaffold and no folder to create — and Serena
was indexed before the first question.

| When | On the cutting route | On the charting route |
|---|---|---|
| Setup runs | straight after the verdict, this session | on the setup run, after charting closes the map |

**On a setup run, read the map and bring Serena up first.** Read the closed map and its closed
tickets, inline, for the facts below. The first run's Serena server is gone: run `check-code`
and, where the map's Serena verdict is yes, register and start the server as under *Before the
first question*, before step 5.

**The line holds exactly as in the bootstrap:** before every write, *does this land inside the
repo?* Inside → **dispatch it**, with no question beyond the `orchestrator-mode` Approval
rule. Anywhere else, or no path at all → show it and wait. **The one change is what sits
inside the repo:** the user's code. Setup writes `CLAUDE.md` and the generated agent and skill
files, and **never touches a line of existing code**.

| # | Step | What changes on an adopted repo |
|---|---|---|
| 1 | **Ask the allowlist questions, and wait** | asked and written as under [the allowlist questions](#the-allowlist-questions), `main`-branch question included. Skipped where a line for this repo is already there, as after a new repo's history push |
| 3 | **Write `CLAUDE.md`** | the six things — stack, commands, branch, layer chain, Serena verdict, settled names — copied from the closed map, **never chosen**. A prototype's own `CLAUDE.md` is kept and the six added to it. The branch is `git symbolic-ref refs/remotes/origin/HEAD`, and where that is unset, as on a freshly wired `origin`, the folder's current branch. **Dispatched** to the no-specialist fallback (`dispatch-weight`): general-purpose at tier `standard` (borderline: one file, but it merges six facts into a prototype's own text), persona *a careful writer adding six facts to a `CLAUDE.md` and keeping every line already in it*, `tdd: not applicable — docs`. Its brief carries the bootstrap's step 3 six-thing table and the six values you read off the map; its Limits: write only `CLAUDE.md`, keep the prototype's own text, no git change, no memory write. A re-run skips this step only where `CLAUDE.md` already states the six as the closed map does |
| 5 | **Generate the layer specialists and the stack skills** | the `adapt-to-stack` skill, unchanged, run by a general-purpose agent at tier `standard` (more than three files), as in the bootstrap's step 5. Each specialist names the folder the code **already** uses for its layer |
| 6 | **Verify the tracker adapter** | nothing. Verify, never install |
| 7 | **Write the two memories** | memory one, *what this project is and who it is for*: charting wrote it on the charting route; on the cutting route the map closed in this session, so **you** draft it. Memory two, *why this stack, why this chain, and what was ruled out*: see below |
| 8 | **Run every seam check, report once, stop** | the same seven rows, every check, every time, run by the seam checker (defined in the bootstrap's step 8; row 2 is *the code builds and runs*). Green: the setup commit, below. Red commits nothing and classifies nothing |

**The memories.** Draft memory two from the *Name the stack* resolution and the map. Where the
stack came with the code, say it was inherited from the code, not chosen, and invent no
rejected alternative. Draft each entry you will write into `memory-batch.md` in this run's
handoff folder with every field the writer takes: `title`, `content`, `context`, `keywords`,
`type` (`ruling`), `importance` (`9`), `tags`, `project_ids` (the one project, by id or name),
`source_files` and, in a multi-repo workspace, `source_repo` (the folder name, under the
workspace, of the repo the `source_files` are relative to; with none, the repo the memory is
about). **Show the exact text, and wait.** On a yes, add the line `approved: yes — <who/when>`
to the file and dispatch @memory-writer at tier `light`, handing it that file's path and its
folder. With no memory server installed the writer skips: say so.

**The setup commit**, green only. @git-operator makes it, dispatched as in the bootstrap's
step 8, the expected starting branch being the one `CLAUDE.md` records: explicit paths, then
`commit -F` a message file, `commit-msg.txt` in this run's handoff folder, whose subject is
`chore(adopt): set up <project> for the solo path` — the tells look for it. **Take the paths
from `git status --short -uall`**, a gate read, never from what the setup writers returned:
`CLAUDE.md` and the files under `.claude/agents/` and `.claude/skills/` that it names, no
others. Where the allowlist answer on `CLAUDE.md` was yes, the dispatch says the repo's
`CLAUDE.md` is allowed; where it was no, neither `CLAUDE.md` nor the generated agents go on
the list. Nothing left to add → no commit: say so, and go on to the handover. **A commit that
comes back `blocked` or `failed` stops there**, with no handover: report it verbatim; `/adopt`
runs again once it is fixed.

**The review of what setup writes is the seam checker's run**, which reads `CLAUDE.md` and the
specialists. The review of each memory, tracker write and allowlist line is the user's yes on
the exact text.

**Then, green only, the handover.** On the setup run, look for the open task titled exactly
**Run /adopt (fresh session)** — charting opened it when the map closed — and propose closing
it. On either route, propose opening one task titled exactly
**Run /cut-backlog (fresh session)**, claimed to the user, unless one is already open. Both are
tracker writes, so draft them as **one poster batch**, `poster-batch-handover.md`: on the setup
run a `close` item naming the incoming task by its literal id; a `create ticket` item with
`key: cut`; and a claim item whose target is `#{cut}`. Show it, mark it and post it as
[every tracker write is a batch](#every-tracker-write-is-a-batch) says. Red writes nothing to
the tracker, and the incoming task stays open.

**Do not write a progress file.** A dead setup run is resumed by running `/adopt` again: the
tells say *setup run*, and each step skips itself as the bootstrap's do.

## Order of operations

```
   read the tells ──► setup run? ──────────────────────────────┐
        │ first run                                             │
   read the ideas file                                          │
   index Serena ──► dispatch @project-surveyor (COLD) ──┐       │
        │                                               │       │
   Q0 ──► class fixed ──► arms the kills                │       │
        │  (novelty: COLD /research — does it exist?)   │       │
   Q1 ──► human, you push once                          │       │
   Q2 ──► human                                         │       │
   Q3 ──► human + COLD /research — the hard part        │       │
   Q4 ──► human, weighed against sunk cost              │       │
   Q5 ──► waits for the survey brief ◄──────────────────┘       │
        │                                                       │
        ├── a hard kill has fired, at any question ──►          │
        │   case for killing ──► KILL, no judge ──► ideas file  │
   ┌────┴─────────────────────────────────────────────┐         │
   │  1. you write THE CASE FOR KILLING — every time   │         │
   │  2. you commit to YOUR verdict                    │         │
   │  3. ONLY THEN do you ask for the user's           │         │
   │  4. either verdict PARK → ask for the trigger     │         │
   └────┬─────────────────────────────────────────────┘         │
        │                                                       │
   build the CASE FILE ──► dispatch pitch-judge ──► independent verdict
        │                                                       │
   resolve ──► KILL │ PARK ──► ideas file, naming the brief      │
        │                                                       │
      BUILD ──► entry point                                     │
        ├── back to /pitch ──► ideas file: unjudged ──► stop    │
        ├── charting ──► repo if none · history · map, open ──► stop
        │                 … charting closes it ──► Run /adopt ──┤
        └── cutting  ──► repo if none · history · map, closed   │
                          │                                     │
                          ▼                                     ▼
                   SETUP: allowlist · CLAUDE.md · specialists · adapter
                          · memories · seam checks · report · commit if green
                          │
                   green ──► close Run /adopt (if open) · open Run /cut-backlog
```

## Where you stop

| You stop when | And you say |
|---|---|
| The verdict is kill or park | the ideas-file entry, and the `next-steps` block |
| The entry point is back to `/pitch` | the unjudged entry, and the block |
| The charting map is seeded | the map by id, and the block. Setup is a later run |
| The allowlist questions | the questions, and the exact line you propose to add |
| A folder with no commit | the path list, and what you left out of it |
| A batch is drafted | every item, exactly as it will post |
| A batch did not post in full | what posted, what is missing, and the block |
| A write lands outside the repo | what you are about to write, and where |
| The setup report is done | nothing more — no classification, no fix, no re-run |
| Something genuinely needs deciding during setup | what it is, and that it belongs on the map, not in setup |

## End with the `next-steps` block

Every outcome ends with it, after its own report. What each one carries:

| Outcome | What landed | What is the user's | Next command, and which session |
|---|---|---|---|
| **Kill or park** | the verdict and the rule behind it, in the ideas file at its path, naming the survey brief | the ideas-file edit; on a park, the trigger, which is theirs to notice | none — this one is over |
| **Back to `/pitch`** | the unjudged entry, naming the folder and the survey brief | the ideas-file edit | `/pitch`, fresh — the kill gate must not inherit this session's view of the folder |
| **Charting** | the repo, created or existing; the folder's first commit by sha, where one was made; the map by id and url, with the closed decision tickets the code made; the ideas file's built line | the ideas-file edit | `/charting` with the map's id filled in, fresh — charting is sized to one session |
| **Cutting, setup green** | the closed map by id; the setup commit's sha and what it staged, or why there is none | the *Run /cut-backlog (fresh session)* task by id, claimed to them; cutting closes it. The ideas-file edit | `/cut-backlog`, fresh — cutting re-reads the whole map |
| **Setup run, green** | as cutting green, plus the closed *Run /adopt (fresh session)* task by id | as cutting green, with no ideas-file edit | as cutting green |
| **Setup, red** | the checks that pass, in the report above; no setup commit, on purpose | classify each failed row as a wrong check or a wrong stack — a wrong stack reopens the map | `/adopt` once they have, in either session — safe to re-run, every finished step skips itself |
| **Setup commit refused** | the green report; the setup files written and not committed | clearing what `@git-operator` reported | `/adopt`, once it is cleared — a setup run |
| **A batch not posted in full** | what did post, by id | the missing items, from `poster.md`. A handover that did not post leaves the incoming task open | `/adopt`, once the cause is fixed |

**Under *Yours now*, name every uncommitted or unposted thing.** Where the ideas file is in a
git repo its edit is an uncommitted change there: name the file, and committing it is the
user's; otherwise there is nothing to commit for it. Add whatever the history step left
uncommitted or unpushed and, on a local-markdown tracker, the new map and ticket files.

## Stop condition

**Adoption is done when a verdict is recorded in the ideas file** — and on build, when the
entry point's own landing exists: the unjudged entry, the open map, or the setup report. A
batch that did not post in full ends the run with the `next-steps` block naming what is
missing.

**It is not done when you have run out of questions**, and it is not done when the setup is
green. A red setup report is a finished run. Adoption's job is the verdict and the entry
point, not a guarantee that the code was good.
