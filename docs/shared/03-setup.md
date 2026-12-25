# 03 — Setup from a clean machine

Order matters: capabilities first, then structure, then flows. You have a working setup
after step 4. Steps 5–8 are additive.

> **There is a script for steps 4–8.**
>
> **On Windows, or if you want the prerequisites spelled out per system**, use
> [the README's per-OS install section](../../README.md#install--step-by-step-for-your-os)
> instead of the lines below — it lists what to install first on Linux, macOS and Windows.
>
> ```bash
> git clone https://github.com/konstantinos-malavazos/claude-code-playbook.git
> cd claude-code-playbook
> ./install.sh          # Windows: powershell -ExecutionPolicy Bypass -File .\install.ps1
> ```
>
> It discovers what is installable by walking `templates/`, lets you pick, installs it,
> fills the placeholders, wires the hooks and then *proves* the wiring by re-reading
> `settings.json`. Four modes:
>
> | | |
> |---|---|
> | `./install.sh` | pick what you want; on a machine that already has an install it pre-ticks what is there |
> | `./install.sh update` | after a `git pull` — refresh what you have, no questions, though it can refuse outright |
> | `./install.sh list` | what is installed, outdated, edited, missing, orphaned or available |
> | `./install.sh remove` | take back what it installed |
>
> **None of them deletes a file you have edited, and only `update` replaces one.** `update`
> refreshes a file you changed and keeps your copy beside it as `<file>.bak` — or
> `.bak.1`, `.bak.2` and so on when an older backup is already there, so no backup is ever
> lost. An edited skill is a folder, so its copy goes to `.playbook-backups/<name>.bak`
> instead: a second folder in `skills/` would load as a second skill. The files you are
> meant to fill in yourself — your `CLAUDE.md`, `repo-allowlist`, `tracker.md`, the views
> and the review-guidelines and memory-schema stubs — are never replaced when they hold
> your content, because an emptied `repo-allowlist` would block every push. `install`
> reports an edited file and skips it, a `settings.json` value of yours that differs is left
> alone and reported, and `remove` deletes only what still matches the hash it recorded or a
> version the playbook shipped. A file it adopted is never deleted at all.
>
> **It stops if Serena is not set up.** `install` and `update` both refuse, before
> writing anything, when there is no Serena registration or plugin anywhere on the
> machine, and print the steps below instead. That is step 2 being enforced rather than
> warned about: every agent that declares Serena tools halts without them, so a no-Serena
> install is a success message over a setup that cannot run.
>
> **It also stops if a recorded answer no longer means what it meant.** `update` replays
> what you answered at first install without asking again — correct only for as long as
> those answers still hold. When a playbook change invalidates one — specifically, a
> recorded delete of `<memory-read-tools>` or `<memory-write-tools>`, which pressing Enter
> used to mean — it refuses before writing anything, names the token and why, and tells
> you to run `./install.sh` again to answer it fresh. Still no prompt: `update` stays
> non-interactive. It stops and hands the question back instead of guessing for you.
>
> **It shows you the whole plan before it writes.** Every destination path, every
> `settings.json` key the hook wiring adds, then a yes/no. No writes nothing.
>
> **It explains the guardrail hooks before installing them** — including that the first
> thing you will notice is Claude being unable to `git push`, that your own `git push` is
> untouched, and the exact line to add to `~/.claude/repo-allowlist` (step 7 below).
>
> **It makes the tracker a choice, not an oversight.** It will not install while the
> tracker is `none` unless you explicitly pick "later" and see what that costs (step 5).
>
> **If you did this by hand already, it can adopt your files.** It finds them, lists
> them, and asks. Adopting changes nothing on disk: it records them as managed so
> `update` keeps them current, and `remove` will never delete them.
>
> The list marks each file that differs from this version, and `./install.sh list` then
> shows it as `outdated` (an older version) or `edited` (not a version your clone knows).
> The next `update` replaces it and keeps your old copy as `<file>.bak`, or under
> `~/.claude/.playbook-backups/` for a skill folder. This also covers files you adopted
> before this behaviour existed. The files you fill in yourself are never replaced when
> they hold your content.
>
> **It cannot do steps 1–3.** Those are Claude Code itself, Serena and Forgetful —
> servers the script cannot provision for you. It reads your `~/.claude.json` to work
> out which Serena route you are on, but you have to have stood Serena up first.
>
> The manual path below stays fully documented. The script is the fast road, not the
> only one, and it is worth reading step 2 and step 8 either way — they are the two
> that fail silently.

> **On the solo path, some of this is not yours to do yet.** Steps 1–3, 5 and 7 are
> machine-level and you need all of them. **Step 4** you do by halves. The **global**
> `CLAUDE.md` is yours now. The repo's is not, because there is no repo yet, and
> [the bootstrap](../solo/04-the-bootstrap.md) writes it. On a one-repo project there is
> no workspace file to write at all. **Step 6** is the layer chain. It is decided during
> [charting's tail](../solo/06-choosing-the-stack.md), and the specialists are generated by
> [the bootstrap](../solo/04-the-bootstrap.md). You cannot name a chain for a stack you
> have not chosen. **Step 8** starts with [`/pitch`](../solo/02-the-kill-gate.md) rather
> than `/start-ticket`, because there is no ticket yet. Come back to 6 and 8 after
> [the seam](../solo/01-the-solo-path.md#the-seam--where-the-solo-path-stops).

---

## Step 1 — Install Claude Code and confirm it runs

Install the CLI (or desktop/IDE), authenticate, and run it once in a scratch folder to
confirm it starts. Pick your effort level in `~/.claude/settings.json` (see
[`../../templates/mcp/settings.json.snippet`](../../templates/mcp/settings.json.snippet)).
That is the session's own setting; the flows' dispatches set their own model and effort.

**Every snippet under `templates/mcp/` is valid JSON with no comments in it.** Paste the
body straight in. What each key and entry means lives in
[`../../templates/mcp/README.md`](../../templates/mcp/README.md). `claude mcp list` is the
check after each edit.

## Step 2 — Stand up Serena (eyes)

Serena is **mandatory** in this playbook, for reading code *and* for editing it
([04-serena.md](04-serena.md#mandatory-not-preferred)). So get this step right before
anything else. Pick Route B (or Route A, once it works again). Route C is an optional extra for later.

**Serena 2.x breaks this playbook — pin `serena-agent==1.7.0`.** Serena 2.0 (October
2026) replaced the per-operation tools with three: `activate_project`,
`initial_instructions` and a Python REPL, `serena_repl`. The tools the agents declare —
`find_symbol`, `get_symbols_overview`, `replace_symbol_body`, `rename_symbol` and the rest
— no longer exist, so they are stripped from every `tools:` list and the agents launch
with no code tools. 1.7.0 serves every Serena tool the agents declare.

**Route B — MCP server pinned to 1.7.0 (recommended).** Register Serena yourself, pinned.
Globally, for every repo:

```bash
claude mcp add --scope user serena -- uvx --from serena-agent==1.7.0 serena start-mcp-server \
  --context agent --project-from-cwd --enable-web-dashboard false
```

`--project-from-cwd` activates the project from the nearest folder above the working
directory that holds `.serena/project.yml` or `.git`, which is why one user-scope entry
works across repos. The same command works as a project entry in `<workspace>/.mcp.json`
([`../../templates/mcp/project.mcp.json.snippet`](../../templates/mcp/project.mcp.json.snippet)).
It needs `uv` on PATH.

**Route A — plugin (currently broken).** The `serena` plugin from the official
marketplace (`/plugin`) runs `uvx --from git+https://github.com/oraios/serena` — upstream
HEAD, unpinned. **Today that installs Serena 2.x, so route A gives agents with no code
tools.** Use route B until the plugin pins a 1.x release or the agents move to the REPL.

**Route C — one server per repo (optional, for many or large repos).** Instead of one
shared server, each repo gets its own, started only when you need it. Set up A or B first;
the installer offers C once Serena runs. It finds your repos and wires every agent for you —
the steps are in [04-serena.md](04-serena.md#route-c--one-server-per-repo). Skip it unless
one shared server is too slow for you.

### Then: find your tool prefix — this bites

The route decides the tool namespace. The agent templates name Serena's tools
explicitly, so the prefix must match:

| Route | Prefix | Example |
|---|---|---|
| A (plugin) | `mcp__plugin_serena_serena__` | `mcp__plugin_serena_serena__find_symbol` |
| B (`.mcp.json` key `serena`) | `mcp__serena__` | `mcp__serena__find_symbol` |
| C (one server per repo) | `mcp__serena-<key>__` | `mcp__serena-my-repo__find_symbol` |

The templates ship with **`mcp__serena__`**. The installer rewrites it to your route's
prefix, so you only check it. Copying agents by hand instead? Then replace `mcp__serena__`
with your prefix across `~/.claude/agents/` yourself.

> **A wrong prefix fails silently.** An unresolvable name in a `tools:` list does not
> error. The agent simply has *no* code tools and quietly reads whole files instead. That
> is the exact behaviour the mandate exists to prevent. Confirm the real names with
> `/mcp` before trusting a copied agent. Measured on `2.1.226`: `repo-reviewer` declares
> roughly twenty tools and launched with **seven**. **An unfilled `<placeholder>` in a
> `tools:` list disappears the same way** — see step 8.

### Verify
1. Ask Claude for "a symbols overview of `<some file>`" — confirm you get symbols, not a
   file dump.
2. Confirm the **write** tools are present too (`replace_symbol_body`, `rename_symbol`,
   `safe_delete_symbol`). A read-only Serena can't satisfy the mandate.
3. Serena is **per-project**. Each solution/repo is its own Serena project. Activate the
   right one (`activate_project`) before working in it. On Route C there is nothing to
   activate: each server already serves one repo.
4. **Two 1.7.0 traps.** `--context claude-code` hides six tools the agents declare
   (`read_file`, `list_dir`, `find_file`, `search_for_pattern`, `activate_project`,
   `create_text_file`) — use `--context agent`, which exposes all of them. And if Serena 2.x
   ever ran on the machine, 1.7.0 crashes at startup with `ModuleNotFoundError: No module
   named 'serena.dashboard.dashboard_api'` while reading `~/.serena/news_read.pkl`;
   `--enable-web-dashboard false` skips it.

**Optional:** Serena's connect-time prompt tells every agent to call
`initial_instructions`, which the playbook's agents do not need. You can replace it with
`serena prompts create-override system_prompt.yml` — the steps and a replacement text are in
[04-serena.md](04-serena.md#optional-replace-the-connect-time-prompt). The installer does
not write into `~/.serena`, so this is a manual step.

## Step 3 — Stand up Forgetful (memory)

1. Bring up the memory server. **Solo, the simple path is `uvx` with no database:**
   `uvx forgetful-ai --transport http --host 127.0.0.1 --port 8020` stores to SQLite at
   `~/.local/share/forgetful/forgetful.db` and embeds locally (`bge-small-en-v1.5`,
   downloaded on first start). Pass `--host 127.0.0.1`: the default is `0.0.0.0`. To keep
   it running, make it a systemd user service, `~/.config/systemd/user/forgetful.service`:

   ```ini
   [Unit]
   Description=Forgetful MCP memory server
   After=network.target

   [Service]
   ExecStart=%h/.local/bin/uvx forgetful-ai --transport http --host 127.0.0.1 --port 8020
   Restart=on-failure
   RestartSec=5

   [Install]
   WantedBy=default.target
   ```

   Then `systemctl --user daemon-reload && systemctl --user enable --now forgetful`. Logs:
   `journalctl --user -u forgetful -f`. `loginctl enable-linger` keeps it running with no
   login session, and needs no sudo for your own user. Smoke check, no MCP involved:
   `uvx --from forgetful-ai forgetful memory recent --server http://localhost:8020 --json`.

   **For a store a team shares, use PostgreSQL + pgvector instead** (Docker is the easy
   path; keep local embeddings so content stays on the host).
2. Register it as a **global** server in `~/.claude.json`:
   `claude mcp add --scope user --transport http forgetful http://localhost:8020/mcp`
   writes the same entry as
   [`../../templates/mcp/global.claude.json.snippet`](../../templates/mcp/global.claude.json.snippet)
   (the snippet ships a `tracker` entry too — delete it if you don't run one).
   A project-scoped `.mcp.json` entry and a plugin install both work as well, and so does
   connecting it as a **claude.ai connector** — that last route writes nothing to
   `mcpServers` at all, and the installer reads the connector list to find it.
3. Verify: create one test memory, then query it by meaning and confirm it comes back.
4. **Note the tool names now — you will be asked for them.** Forgetful exposes a wrapper
   trio and nothing per-operation, so the same three names answer *both* the read and the
   write question: `mcp__forgetful__execute_forgetful_tool`,
   `mcp__forgetful__discover_forgetful_tools`, `mcp__forgetful__how_to_use_forgetful_tool`.
   `install.sh` offers exactly these pre-filled. There is no `query_memory` tool —
   that is a `tool_name` *argument* to `execute_forgetful_tool`.

   **The prefix depends on how you registered it.** The three names above are the
   registered form. Reached as a claude.ai connector the *same three tools* are named
   `mcp__claude_ai_<connector name>__…` instead — punctuation and spaces become
   underscores and the capitalisation is the connector's own, so a connector listed as
   `claude.ai forgetful` gives `mcp__claude_ai_forgetful__execute_forgetful_tool`.
   `install.sh` derives this and pre-fills the matching form; if you are filling the
   blanks by hand, run `/mcp` and copy the names it shows rather than assuming.
5. **Swap the placeholder memory skill for the filled-in one.**
   `templates/skills/memory-schema/` ships two files: `SKILL.md`, a blank you fill in for
   whatever server you run, and `forgetful.SKILL.md`, already filled in for Forgetful. If
   you run Forgetful, `mv forgetful.SKILL.md SKILL.md` in the **installed** skill
   directory. Skip this and Claude loads the blank and invents call shapes — see
   [05-forgetful.md](05-forgetful.md).
   **`install.sh` now does this for you** when it detects Forgetful; this step is for the
   hand-install path, and for anyone who wants to check it happened.

## Step 4 — Lay down the CLAUDE.md layers

**How many you copy depends on how many repos you work across.** Fill in *your* facts:

| | Copy | To |
|---|---|---|
| **Always** | `templates/claude-md/global.CLAUDE.md` | `~/.claude/CLAUDE.md` |
| **Always** | `templates/claude-md/repo.CLAUDE.md` | `<repo>/CLAUDE.md` (one per repo) |
| **Only with sibling repos** | `templates/claude-md/workspace.CLAUDE.md` | `<workspace>/CLAUDE.md` |

With one repo there is no middle layer: skip the workspace template entirely.

See [06-claude-md-layers.md](06-claude-md-layers.md). **You now have a working setup.**
Claude reads by symbol, remembers across sessions, and knows your conventions.

## Step 5 — Install one tracker adapter

Every flow that touches a ticket states its intent in abstract verbs — *the frontier*,
*is this blocked?* — and **exactly one adapter answers them**. That keeps one tracker in
context instead of four. It also lets the same skill run on Jira at work and markdown
files at home.

1. Pick one from [`../../templates/trackers/`](../../templates/trackers/) — GitHub, Jira,
   or local markdown. (GitLab ships as a *shape*, not a working adapter; see its file.)
2. Copy it to **`~/.claude/tracker.md`** and fill in its placeholders — including the
   *"is this a shared place?"* answer, which decides whether writes need your approval.
3. Point your global `CLAUDE.md` at that path so it loads every session.

**One installed at a time, at a fixed path.** Skills reference the path, never the tracker,
so switching trackers later is a file swap and nothing else changes.

## Step 6 — Adapt the implementation chain

Define your `layer-1 → layer-2 → …` chain and write it into the repo's `CLAUDE.md`
([`../../templates/claude-md/repo.CLAUDE.md`](../../templates/claude-md/repo.CLAUDE.md)).
That is the hand-written part. `/adapt-to-stack` generates one specialist agent, its
slice-mode variant and one standards skill per layer from it. This is the single most
important adaptation. See
[11-adapting-to-your-stack.md](11-adapting-to-your-stack.md).

## Step 7 — Add the guardrail hooks

Copy the hooks you want from `templates/hooks/` into `~/.claude/hooks/` and wire them in
`~/.claude/settings.json`. **Copy the `_lib/` folder with them.** Every hook loads its shared
code from `~/.claude/hooks/_lib/`, and a blocking hook that cannot find it blocks every
call. Start with:

- `block-dangerous-git.sh` — no reset --hard / force / --no-verify, no push unless the
  repo is allowlisted, and no push to `main`, `master` or `develop` unless its allowlist
  line says `trunk-push` yes
- `block-mcp-writes.sh` — read-only veto on the tracker + git-host MCP
- `block-infra-staging.sh` — sorts `.claude/`: `agents/` and `skills/` through, `CLAUDE.md`
  if allowlisted, the rest blocked
- `block-secret-staging.sh` — no `.env`, key files or credential-shaped names
- `block-unexplained-long-hold.sh` — no `Bash` or `PowerShell` call asking for more than the default
  timeout unless its `description` says how long you expect it to take

`handoffs-only.sh` is not wired here. It belongs to the three reviewer agents, which wire it
in their own frontmatter. Copy it with the hooks; leave it out of `settings.json`.

**Also create `~/.claude/repo-allowlist`, empty.** Copy the comments out of
`templates/hooks/repo-allowlist.sample` and add nothing. Two of the hooks above read it.
With no entries every repo answers **no** to every question the file holds, which is the safe
default. A repo gets its line the first time a project needs one: the bootstrap's step 1 and
`/adopt` ask the questions, show you the exact line, and write it only after your yes. For a
repo neither of them runs on, you add the line yourself.

**Verify each hook fires, live, before you trust it.** In a scratch repo, feed each
blocking hook a command it must refuse and confirm Claude Code *blocks* it — a `git push`,
a `git add -A`, a `git add .env`, and a write-class call on your tracker MCP. You are
checking the **wiring**, and this is the only step that can. A hook can be perfectly
written, executable, and simply not referenced by your `settings.json`. Then nothing
happens and nothing complains.

**`bash templates/hooks/test-hooks.sh` is not a substitute for this and cannot be.** It
runs the scripts standalone and never sees your `settings.json`. So it answers a different
question: *are the patterns right and do the hooks fail closed?* That is worth running
after you edit a hook. The one thing it structurally cannot tell you is whether any of
them is wired in.

## Step 8 — Add the flows, one at a time

Copy `templates/commands/start-ticket.md` → `~/.claude/commands/`, plus the agents it
references (`ticket-analyzer`, `context-gatherer`, `repo-gatherer` for multi-repo tickets,
`planner`, `repo-reviewer`, `release-reviewer`). **The layer specialists are not among them.** They are facts about one
codebase. They live in that repo's own `.claude/agents/` and are generated from its
`CLAUDE.md` ([11-adapting-to-your-stack.md](11-adapting-to-your-stack.md)), not copied here
by hand. Run it on a small real ticket. Once that is smooth, add
`/fix-ticket`, `/test-ticket`, `/end-of-day`, `/garden-memory` as the need arises.

**Fill or delete every `<placeholder>` in the copied agents first, and then grep to prove
you did.** The harness accepts an unfilled one and fails three different ways, none of
them at install time. A placeholder in `tools:` is stripped in silence, and the agent runs
anyway. One in `model:` fails on first dispatch. One in `name:` registers the agent under
the literal placeholder and then refuses to dispatch it. One line catches all three:

```bash
grep -rnE '^(name|model|tools):.*<[a-z][a-z-]*>' --include='*.md' ~/.claude/agents/ ~/.claude/skills/ <repo>/.claude/
```

Expect no output. `<TICKET-ID>` and `<workspace>` inside a `description:` or a body are
meant to stay, because the grep only reads those three keys.

**`<repo>/.claude/` is in that list on purpose** — swap in a repo you have run
`/adapt-to-stack` on. The layer specialists are never installed into `~/.claude/`; they are
generated into the repo's own `.claude/agents/`
([11-adapting-to-your-stack.md](11-adapting-to-your-stack.md)), and their `tools:` line
carries a placeholder exactly as the agent templates you just copied do. A grep that stops
at the two home directories cannot see the one set of agents no installer check reaches
either. This is the same command as check 10 in
[`templates/README.md`](../../templates/README.md), and the two copies are meant to stay
identical: fix one and you have left the other pointing the wrong way.

**The installer asks for no model id.** Every dispatch sets its model and effort from the
tier ladder, as a family alias, so there is nothing to record. An older install did ask, and
wrote a `modelSettings` entry into `~/.claude/settings.json`; that entry is left in place —
remove it yourself if you no longer want it. Verify check `1c` still looks for a leftover
`<fast-model-id>` or `<strong-model-id>` in an installed file, which only a stale install can
have; its remedy is `./install.sh update`.

**Fill the memory placeholders in — do not delete them.** A memory server is required
([02-prerequisites.md](02-prerequisites.md)) and `install.sh` refuses to run without one, so
"I have no memory server" is not a state this playbook supports. Running **Forgetful**, the
answer to both `<memory-read-tools>` and `<memory-write-tools>` is its wrapper trio (step 3
above). Running **something else**, fill them with your own server's tool names — `/mcp` in
Claude Code lists them. Deleting them leaves the agents running, looking right, and
remembering nothing.

The tracker placeholders are the ones still legitimately deleted, and none is a
question the installer asks — they follow from the adapter you picked.
`<tracker-read-tools>` is MCP tool names, so it is deleted wherever there is no MCP server:
the GitHub adapter is `gh`, and local markdown is files on your own disk.
`<tracker-shell-tools>` is the other half of the same question and goes the other way — it
is filled with `Bash` on those CLI adapters and deleted on Jira and on local markdown, which
need no shell to reach a ticket. It exists because
`ticket-analyzer` is the one agent whose whole job is reading the tracker and which grants
no shell of its own, and it is the first agent `/start-ticket` runs. Full table:
[`../../templates/agents/README.md`](../../templates/agents/README.md#an-unfilled-placeholder-is-not-an-error).

`<tracker-write-tools>` is what `@poster` posts with. It is filled with `Edit` on local-markdown and deleted on every other route: on a CLI route `<tracker-shell-tools>` carries the writes, and on an MCP route `@poster` hands the approved text back for you to post.

> **The grep above is only half the check.** It finds blanks that are *still there*, and a
> deleted token is not a remaining token — which is exactly how an install with no memory
> tools used to report success. The installer's verify step now checks the other half, that
> the tools are actually *present*. By hand, from a clone of this repo, with `MEM` set to
> any one tool name you filled in:
>
> ```bash
> MEM=mcp__forgetful__execute_forgetful_tool
> for t in $(grep -lE '<memory-(read|write)-tools>' templates/agents/*.md); do
>   a=~/.claude/agents/$(basename "$t")
>   [ -f "$a" ] && grep -q "$MEM" "$a" || echo "MISSING memory tools: $a"
> done
> ```
>
> Expect no output. Anything listed is an installed agent that was supposed to reach memory
> and cannot.

**The three `*-massive` commands are team-only, come later, and only together.**
`/start-massive`, `/resume-massive` and `/build-chart-ticket` are one flow for tickets too
foggy to plan ([../team/03-massive-tickets.md](../team/03-massive-tickets.md)). Installing one
of the three on its own does nothing. They also need:

- a tracker adapter (step 5);
- these skills: `charting`, `grilling`, `research`, `prototype`, `orchestrator-mode`,
  `dispatch-weight`, `check-code`, `code-access`, `commit-conventions`, `context-checkpoint`,
  `next-steps`, `tdd`, and `memory-schema` and `memory-lint` for the memory writer;
- these agents: `@context-gatherer`, `@planner`, `@serena-lookup`, `@repo-reviewer`,
  `@release-reviewer`, `@map-reviewer`, `@git-operator`, `@poster` and `@memory-writer`.

`/build-chart-ticket` uses the layer specialists `/adapt-to-stack` generates, and falls back
where a layer has none.

**Solo, skip all three and install the `charting` skill on its own.** It is what stage 2 of
the solo path runs ([../solo/03-charting.md](../solo/03-charting.md)). It is also how you
chart a foggy effort on a repo you already shipped: same skill, no commands wrapped around
it, each make handed to `/start-ticket`.

## Retired units

These no longer ship:

- the `encode-codebase` command;
- the `encoder`, `encode-recon`, `encode-rechecker` and `encode-corrector` agents;
- the `memory-tag-lint` skill (replaced by `memory-lint`).

Serena reads code structure live. Memory keeps only what reading the code would not tell you.

`./install.sh update` deletes none of these. (It does delete a few other withdrawn files,
unless you changed or adopted them.) While any of these files is still on disk, it lists
them and points here. Delete them by hand. After that, the next `update` stops tracking them.

In Git Bash, macOS or Linux:

```bash
rm -f ~/.claude/commands/encode-codebase.md \
      ~/.claude/agents/encoder.md ~/.claude/agents/encode-recon.md \
      ~/.claude/agents/encode-rechecker.md ~/.claude/agents/encode-corrector.md
rm -rf ~/.claude/skills/memory-tag-lint
```

In PowerShell:

```powershell
$c = "$env:USERPROFILE\.claude"
Remove-Item -ErrorAction SilentlyContinue "$c\commands\encode-codebase.md", "$c\agents\encoder.md", "$c\agents\encode-recon.md", "$c\agents\encode-rechecker.md", "$c\agents\encode-corrector.md"
Remove-Item -Recurse -ErrorAction SilentlyContinue "$c\skills\memory-tag-lint"
```

If you set `CLAUDE_HOME`, use that folder instead of `~/.claude`.

Then open the `CLAUDE.md` of every repo you set up. If it has a `## Memory encoding` section,
delete it: from that heading down to the line before the next `## ` heading.

---

## Minimum viable version

If you want the smallest useful thing first: **Steps 1–4 only.** Serena + Forgetful + the
CLAUDE.md layers already change how every session feels. Add flows and hooks when the
manual repetition starts to hurt.
---
> **Last verified against:** Claude Code `2.1.226` — August 2026
