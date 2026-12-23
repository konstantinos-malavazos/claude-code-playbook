# MCP config snippets

Three files, three destinations. **Each snippet is valid JSON with no comments in it.**
Copy the body straight into your file. Nothing needs to be stripped. Everything that used
to be a `//` line lives here, under the entry it explains.

| Snippet | Merge into | Scope |
|---|---|---|
| [`global.claude.json.snippet`](global.claude.json.snippet) | `~/.claude.json` | every project |
| [`project.mcp.json.snippet`](project.mcp.json.snippet) | `<workspace>/.mcp.json` | one working copy |
| [`settings.json.snippet`](settings.json.snippet) | `~/.claude/settings.json` | effort level, hooks wiring |

Merge the `mcpServers` entries into your existing file rather than replacing it, and keep
secrets in environment variables.

## Rules for every server entry

**`"type"` is REQUIRED**: `stdio` | `http` | `sse` | `ws`. An entry with a `url` and no
`type` is read as a **stdio** server and skipped with an error naming it.

**`${VAR}` expands from your environment.** If the variable is UNSET and has no
`:-default`, the config still loads and the literal `${VAR}` text is used. The server
starts with a garbage token, and only `claude mcp list` warns. Use `${VAR:-default}` where a
fallback makes sense.

**Run `claude mcp list` after every edit.** It names each config file and its state, so it
catches both halves of what goes wrong here: a file that doesn't parse is reported as
`[Failed to parse]` with its path, and an unexpanded `${VAR}` draws a warning. It does
**not** validate `~/.claude/settings.json`. That file's own check is a real session.

---

## `~/.claude.json` — global servers

Global scope is for servers that aren't tied to one working copy:

- **`forgetful`** (memory) is global — your knowledge spans projects.
- **`tracker`** is global — the same tracker across projects.

Serena is **project** scope instead (below), because it indexes a working copy.

### `tracker`

**Name the key `tracker`, not after your vendor.** The guardrail hooks match on
`mcp__tracker__*`. The adapter at `~/.claude/tracker.md` is what knows the vendor.
Omit this server entirely if your tracker is local markdown files.

### `db` — optional, not in the snippet

A read-only staging DB server for data sampling:

```json
"db": { "type": "stdio", "command": "...", "env": { "CONN": "${STG_DB_CONN}" } }
```

---

## `<workspace>/.mcp.json` — project servers

These are tied to THIS working copy. Enable them in
`<workspace>/.claude/settings.local.json` via `"enabledMcpjsonServers"` (or
`"enableAllProjectMcpServers": true`).

### `serena`

**This is the recommended route** (see
[`docs/shared/03-setup.md`](../../docs/shared/03-setup.md) step 2). It runs Serena pinned
to `serena-agent==1.7.0`: the `serena` plugin runs unpinned upstream HEAD, which is now
Serena 2.x, and 2.x drops the per-operation tools the agents declare. `--context agent`
exposes every tool the agents need (`claude-code` hides six of them), and
`--enable-web-dashboard false` stops a crash on a machine where 2.x once ran. The same
entry also works user-wide, via `claude mcp add --scope user serena -- uvx ...`;
`--project-from-cwd` picks the project from the working directory.

If you installed the plugin anyway, **delete this entry**: two registrations means two
tool namespaces, which means confusion.

**Tool prefix — this must match what your agents' `tools:` lists say:**

| Route | Prefix |
|---|---|
| this `.mcp.json` entry (key `serena`) | `mcp__serena__find_symbol` |
| the plugin install | `mcp__plugin_serena_serena__find_symbol` |
| route C, one server per repo | `mcp__serena-<key>__find_symbol` |

Route C needs no entry here. Its servers are not in any `.mcp.json`: the installer writes
each one into the agents that use it, as an inline `mcpServers:` list in the agent's
frontmatter (`- serena-<key>: {type: http, url: http://127.0.0.1:<port>/mcp}`). See
[`docs/shared/04-serena.md`](../../docs/shared/04-serena.md#route-c--one-server-per-repo).

A prefix that doesn't resolve fails **silently**: the agent gets no code tools and falls
back to reading whole files. Verify with `/mcp`.

**The rule is wider than the prefix.** *Any* unresolvable name in a `tools:` list is
stripped at launch with no error: a wrong `mcp__` prefix, a server you never registered,
and an unfilled `<memory-read-tools>` / `<tracker-read-tools>` placeholder all land in the
same place. Confirmed by execution on `2.1.226`: `repo-reviewer` declares roughly twenty
tools and launched with seven, saying nothing. So this warning applies to the placeholders
in the agent templates too, not only to the Serena prefix —
[`../agents/README.md`](../agents/README.md#an-unfilled-placeholder-is-not-an-error).

### `gitlab` / `github`

Pick ONE git host, or keep both if your org uses both. The snippet ships `gitlab`; the
GitHub equivalent is:

```json
"github": {
  "type": "stdio",
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-github"],
  "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}" }
}
```

---

## `~/.claude/settings.json` — model, env, hooks

### `model` and `effortLevel`

`effortLevel` takes `"low"` | `"medium"` | `"high"` | `"xhigh"`.

**There is no `theme` key in this snippet, on purpose.** It could not be confirmed in the
settings key reference, and an unrecognised key here is ignored **silently**. A line that
does nothing looks exactly like one that works. Set your theme with `/config` instead.

### `modelSettings` — no longer written by the installer

Earlier versions of the installer merged a per-model `modelSettings` effort default into
`~/.claude/settings.json`, keyed by the two model ids it asked for. It no longer asks for
model ids and no longer writes that entry: every dispatch now sets its own `model` and
`effort` from the tier ladder in the `dispatch-weight` skill, so a session default would
change nothing a flow runs. **An entry an older install wrote is left untouched** — remove it
yourself if you no longer want it. `remove` still takes out the entries an older install
recorded as its own.

### `cleanupPeriodDays`

Claude Code deletes session transcripts older than `cleanupPeriodDays`, which defaults
to 30 days. The snippet keeps them for 90. Anything that reads past sessions needs them
still on disk: the token ledger in [team 01](../../docs/team/01-metrics.md) walks them,
and a look back at how memory was used covers more than a month. A transcript the
cleanup has removed is gone.

### `env`

Environment variables available to MCP config (`${VAR}`) and to hooks. **Never inline
secrets** — tokens should come from your real environment, not be written here.

### `hooks`

The `hooks` block in the snippet is the same content as
[`../hooks/settings-hooks.snippet.json`](../hooks/settings-hooks.snippet.json). Keep only
the hooks you actually installed into `~/.claude/hooks/`. What each one does is in
[`../hooks/README.md`](../hooks/README.md).
