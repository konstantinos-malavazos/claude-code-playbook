#!/usr/bin/env python3
"""
install-lib.py — the correctness half of the playbook installer.

`install.sh` owns the UX (stage progress, prompts, confirmation gates). This file
owns everything where being wrong is silent: discovering what is installable,
hashing what we wrote, merging shared JSON without clobbering, and proving a hook
is actually wired.

One invariant runs through the whole file, and it is the reason merge, upgrade and
remove all behave the way they do:

    THE INSTALLER NEVER OVERWRITES OR DELETES SOMETHING THE USER CHANGED.

Every subcommand prints JSON to stdout. Human-readable reporting is install.sh's job.
"""

import hashlib
import json
import os
import re
import socket
import subprocess
import sys

# Windows Python opens stdout in TEXT mode, so every "\n" written below leaves the
# process as "\r\n". install.sh reads the TSV this file prints with `read -r`, which
# splits on "\n" and leaves the "\r" on the last field — the destination path. Under
# Git Bash that installs every unit under a name ending in CR: the harness never loads
# it, the placeholder fill and the Serena rewrite cannot open it, and the manifest
# hashes a path that no longer exists — which leaves update, list and remove all
# convinced nothing was ever installed. Force LF and the whole class goes away.
reconfigure = getattr(sys.stdout, "reconfigure", None)
if reconfigure is not None:
    reconfigure(newline="\n")
del reconfigure

# ---------------------------------------------------------------------------
# What is never installed into ~/.claude/
# ---------------------------------------------------------------------------
# These are templates that /adapt-to-stack generates PER LAYER, PER REPO into that
# repo's own .claude/. Their frontmatter carries a <layer> placeholder in `name:`,
# which registers an undispatchable agent if it ever lands in ~/.claude/agents/.
#
# Written with "/" separators and compared through _unit_rel, which normalises the
# separator first. Under Git Bash this file runs on a WINDOWS python, where
# os.path.relpath returns "skills\\engineering-standards" — a raw comparison misses
# every entry here, each becomes an ordinary unit, and skill:adapt-to-stack picks
# up a skill:engineering-standards edge that drags one of them into `recommended`.
# The install then fails its own placeholder gate on a unit nobody chose.
NEVER_INSTALL = {
    "agents/layer-specialist.md",
    "agents/slice-layer-specialist.md",
    "skills/engineering-standards",
    "skills/write-core",
}

# README.md is documentation for the template set, not an installable unit. It may
# also show illustrative `model:` / `tools:` lines with tokens that would trip the
# placeholder gate if copied.
SKIP_NAMES = {"README.md"}

# test-hooks.sh is run from the clone against the templates. It is not a hook and is
# never wired into settings.json — see docs/shared/03-setup.md step 7.
SKIP_HOOKS = {"test-hooks.sh"}

# Hooks this clone shipped once and has withdrawn. An update unwires them and deletes the
# installed copy rather than reporting an orphan: a retired hook that stays wired keeps
# running with no template behind it.
RETIRED_HOOKS = {"cleanup-handoffs"}

# Other units withdrawn on purpose. An update deletes the installed copy it wrote, never a
# changed or adopted one. Every other withdrawn unit is only reported, as an orphan.
RETIRED_UNITS = {"command:feeling-lucky", "command:feeling-very-lucky", "agent:decision-steward"}

# The frontmatter keys the harness resolves. A placeholder left in any of these fails
# silently or on first dispatch; anywhere else in the file it is prose and stays --
# with one allow-listed exception, RETIRED_MODEL_TOKENS below.
BLOCKING_KEYS = ("name", "model", "tools")
BLOCKING_RE = re.compile(r"^(name|model|tools):.*?(<[a-z][a-z-]*>)", re.MULTILINE)
TOKEN_RE = re.compile(r"<[a-z][a-z-]*>")

# The exception, kept for COMPARISON ONLY. An older installer asked for two model ids and
# filled these two tokens anywhere in a file, prose included. No shipped template carries
# them any more and no install asks for them, but an older install's manifest still
# records their answers and its files still hold the filled ids. _as_installed re-fills
# older committed versions with them, so _matches_a_shipped_version reads such a file as
# `outdated`, not as `edited`. Filled from `values` only and never from `delete`: a prose
# token deleted to the empty string leaves a mangled sentence with no marker that
# anything was lost. Every other lowercase token (<repo>, <workspace>, <n>, the memory
# tools) stays prose and survives.
RETIRED_MODEL_TOKENS = ("<strong-model-id>", "<fast-model-id>")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def out(obj):
    json.dump(obj, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")


def read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_tree(path):
    """Hash a directory as the sorted sequence of (relpath, content-hash).

    A skill is one unit — SKILL.md and template.sh together — so it gets one hash.
    Renaming or dropping a file inside it changes the hash, which is what makes the
    'has the user edited this?' check work for multi-file units.
    """
    h = hashlib.sha256()
    for rel in sorted(_walk_rel(path)):
        h.update(rel.encode("utf-8"))
        h.update(sha256_file(os.path.join(path, rel)).encode("utf-8"))
    return h.hexdigest()


def _walk_rel(root):
    for dirpath, _dirnames, filenames in os.walk(root):
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            yield os.path.relpath(full, root)


def _unit_rel(src, templates):
    """The templates-relative path of a unit, in the one form NEVER_INSTALL uses.

    Both separators are folded to "/" rather than just os.sep: a posix python handed
    a backslash path would otherwise miss the entries too.
    """
    return os.path.relpath(src, templates).replace(os.sep, "/").replace("\\", "/")


def hash_path(path):
    if os.path.isdir(path):
        return sha256_tree(path)
    if os.path.isfile(path):
        return sha256_file(path)
    return None


def load_json(path, default=None):
    """Read a JSON file, tolerating absence and emptiness but not corruption.

    A corrupt shared file is raised, never silently replaced — settings.json is the
    user's, and overwriting one we failed to parse is the clobber this file exists
    to prevent.
    """
    if not os.path.exists(path):
        return {} if default is None else default
    raw = read(path).strip()
    if not raw:
        return {} if default is None else default
    return json.loads(raw)


def save_json(path, data):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp = path + ".playbook-tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


# ---------------------------------------------------------------------------
# discover — walk templates/, never a hardcoded unit list
# ---------------------------------------------------------------------------

def discover(templates, claude_home):
    """Build the installable unit set by walking the template tree.

    Adding a new skill or agent to the repo must not require editing this file, so
    nothing here names a unit. The only hardcoded knowledge is NEVER_INSTALL (units
    that are generated per-repo) and the destination each KIND maps to.
    """
    units = {}

    def add(uid, kind, src, dest, **extra):
        if _unit_rel(src, templates) in NEVER_INSTALL:
            return
        unit = {
            "id": uid,
            "kind": kind,
            "src": src,
            "dest": dest,
            "needs": [],
            "source_hash": hash_path(src),
            "installed_hash": hash_path(dest),
        }
        unit.update(extra)
        units[uid] = unit

    adir = os.path.join(templates, "agents")
    for fn in sorted(os.listdir(adir)) if os.path.isdir(adir) else []:
        if not fn.endswith(".md") or fn in SKIP_NAMES:
            continue
        name = fn[:-3]
        add("agent:" + name, "agent",
            os.path.join(adir, fn),
            os.path.join(claude_home, "agents", fn))

    # skills — the whole directory is one unit, so `wizard` is two files or none --
    sdir = os.path.join(templates, "skills")
    for dn in sorted(os.listdir(sdir)) if os.path.isdir(sdir) else []:
        full = os.path.join(sdir, dn)
        if not os.path.isdir(full):
            continue
        add("skill:" + dn, "skill", full,
            os.path.join(claude_home, "skills", dn))

    cdir = os.path.join(templates, "commands")
    for fn in sorted(os.listdir(cdir)) if os.path.isdir(cdir) else []:
        if not fn.endswith(".md") or fn in SKIP_NAMES:
            continue
        name = fn[:-3]
        add("command:" + name, "command",
            os.path.join(cdir, fn),
            os.path.join(claude_home, "commands", fn))

    hdir = os.path.join(templates, "hooks")
    for fn in sorted(os.listdir(hdir)) if os.path.isdir(hdir) else []:
        if not fn.endswith(".sh") or fn in SKIP_HOOKS:
            continue
        name = fn[:-3]
        add("hook:" + name, "hook",
            os.path.join(hdir, fn),
            os.path.join(claude_home, "hooks", fn),
            executable=True)

    # the library every hook sources from _lib/ beside it: one directory unit, like a
    # skill, and never a hook of its own, so it is never wired
    ldir = os.path.join(hdir, "_lib")
    if os.path.isdir(ldir):
        add("support:hook-lib", "hook-lib", ldir,
            os.path.join(claude_home, "hooks", "_lib"))

    # route C's kit: one directory unit, like the hook library, installed only on route C
    kdir = os.path.join(templates, "serena")
    if os.path.isdir(kdir):
        add("support:serena-kit", "serena-kit", kdir,
            os.path.join(claude_home, "serena"), route_c_only=True)
    if "hook:serena-leftover-notice" in units:
        units["hook:serena-leftover-notice"]["route_c_only"] = True

    # the allowlist the blocking hooks read; installed with comments, zero entries
    sample = os.path.join(hdir, "repo-allowlist.sample")
    if os.path.exists(sample):
        add("support:repo-allowlist", "allowlist", sample,
            os.path.join(claude_home, "repo-allowlist"))

    # trackers — exactly one, at a fixed path ------------------------------
    tdir = os.path.join(templates, "trackers")
    for fn in sorted(os.listdir(tdir)) if os.path.isdir(tdir) else []:
        if not fn.endswith(".md") or fn in SKIP_NAMES:
            continue
        name = fn[:-3]
        add("tracker:" + name, "tracker",
            os.path.join(tdir, fn),
            os.path.join(claude_home, "tracker.md"),
            exclusive="tracker")

    # views — shipped empty, filled by a skill, opened by a human ----------
    vdir = os.path.join(templates, "views")
    for fn in sorted(os.listdir(vdir)) if os.path.isdir(vdir) else []:
        if not fn.endswith(".html"):
            continue
        add("view:" + fn[:-5], "view",
            os.path.join(vdir, fn),
            os.path.join(claude_home, fn))

    # Only the global layer has a machine-level destination. repo.CLAUDE.md and
    # workspace.CLAUDE.md are per-repo/per-workspace: the installer does not know
    # which repo you mean, so it reports them instead of guessing a path.
    gmd = os.path.join(templates, "claude-md", "global.CLAUDE.md")
    if os.path.exists(gmd):
        add("claude-md:global", "claude-md", gmd,
            os.path.join(claude_home, "CLAUDE.md"))

    _link_dependencies(units, templates)
    return units


def _link_dependencies(units, templates):
    """Discover command→agent, command→command, →skill and agent→hook edges from the bodies.

    An agent gets skill and hook edges only. See the comments in the loop for why the
    agent and command kinds stop at a command.

    Every edge is grepped out of the template text, so a new unit never needs a line
    here. Each discovered reference is INTERSECTED with what actually exists on disk
    before it becomes a dependency — a command may legitimately name an agent this
    repo does not ship, and demanding a file for it would make that command
    permanently uninstallable.
    """
    agents = {u["id"].split(":", 1)[1] for u in units.values() if u["kind"] == "agent"}
    skills = {u["id"].split(":", 1)[1] for u in units.values() if u["kind"] == "skill"}
    commands = {u["id"].split(":", 1)[1] for u in units.values() if u["kind"] == "command"}
    hooks = {u["id"].split(":", 1)[1] for u in units.values() if u["kind"] == "hook"}

    for unit in units.values():
        if unit["kind"] not in ("command", "skill", "agent"):
            continue
        body = _unit_text(unit["src"])
        me = unit["id"].split(":", 1)[1]
        needs = set()

        # @agent and /command edges are a COMMAND's business. An agent that names
        # another agent, or the command that dispatches it, is describing where it
        # sits in a flow — it is not declaring a file it cannot work without. Reading
        # those out of an agent would drag half the pipeline into a selection of one.
        if unit["kind"] != "agent":
            for ref in set(re.findall(r"(?<![\w./-])@([a-z][a-z0-9-]+)", body)):
                if ref in agents:
                    needs.add("agent:" + ref)
            # The lookbehind is load-bearing: without it a relative doc link like
            # `../../commands/resume-ticket` reads as a /resume-ticket invocation and
            # invents an edge that drags an unrelated command into the selection.
            for ref in set(re.findall(r"(?<![\w./-])/([a-z][a-z0-9-]+)", body)):
                if ref in commands and ref != me:
                    needs.add("command:" + ref)

        # Skills are everyone's business, agents included. "Load the `dispatch-weight`
        # skill and classify each fix" is an instruction that fails SILENTLY when the
        # skill is not installed: the load finds nothing and the agent carries on with
        # the step undone. Thirteen agents said that and declared nothing, so a
        for ref in set(re.findall(r"`([a-z][a-z0-9-]+)`", body)):
            if ref in skills and ref != me:
                needs.add("skill:" + ref)

        # A hook an agent wires in its own frontmatter runs only if the file is there.
        # Missing, the call is a non-blocking error and the tool call it guards goes
        # through, so the agent pulls the hook in.
        if unit["kind"] == "agent":
            for ref in set(re.findall(r"hooks/([A-Za-z0-9_-]+)\.sh", body)):
                if ref in hooks:
                    needs.add("hook:" + ref)

        unit["needs"] = sorted(needs)

    # The blocking hooks answer both their questions from the allowlist; without it
    # they read a missing file. A hook that sources _lib/ refuses every call without
    # the library. Installing a hook pulls in what it names.
    for unit in units.values():
        if unit["kind"] != "hook":
            continue
        text = _unit_text(unit["src"])
        if "repo-allowlist" in text:
            unit["needs"] = sorted(set(unit["needs"]) | {"support:repo-allowlist"})
        if "_lib/" in text and "support:hook-lib" in units:
            unit["needs"] = sorted(set(unit["needs"]) | {"support:hook-lib"})
        # Anchored on the kit's own file names: `.serena/` is a project folder that the
        # staging hooks name, and it is not the kit.
        if re.search(r"(?<![\w.-])serena/serena[_-]", text) and "support:serena-kit" in units:
            unit["needs"] = sorted(set(unit["needs"]) | {"support:serena-kit"})
        # A hook that runs a skill's script refuses its calls when that skill is absent.
        for ref in set(re.findall(r"skills/([a-z][a-z0-9-]+)/", text)):
            if ref in skills:
                unit["needs"] = sorted(set(unit["needs"]) | {"skill:" + ref})

    # The kit's .sh wrappers source the hook library the same way a hook does.
    kit = units.get("support:serena-kit")
    if kit and "support:hook-lib" in units and "_lib/" in _unit_text(kit["src"]):
        kit["needs"] = sorted(set(kit["needs"]) | {"support:hook-lib"})


def _unit_text(src):
    if os.path.isdir(src):
        parts = []
        for rel in sorted(_walk_rel(src)):
            try:
                parts.append(read(os.path.join(src, rel)))
            except (UnicodeDecodeError, OSError):
                continue
        return "\n".join(parts)
    try:
        return read(src)
    except (UnicodeDecodeError, OSError):
        return ""


def resolve_deps(units, selected):
    """Close the selection over its dependency edges.

    Returns (full_set, pulled_in) so install.sh can show the user exactly what their
    tick dragged along — decision 5 says auto-tick, but visibly.
    """
    full = set(selected)
    pulled = set()
    frontier = list(selected)
    while frontier:
        uid = frontier.pop()
        for need in units.get(uid, {}).get("needs", []):
            if need not in full:
                full.add(need)
                pulled.add(need)
                frontier.append(need)
    return sorted(full), sorted(pulled)


# ---------------------------------------------------------------------------
# placeholders
# ---------------------------------------------------------------------------

def scan_placeholders(paths):
    """Return the distinct blocking tokens across the given files.

    Blocking means: present in a `name:`, `model:` or `tools:` line. The same token
    in a description or a body is prose that is meant to survive, which is why the
    acceptance grep in 03-setup.md reads only those three keys.
    """
    found = {}
    for path in paths:
        files = [os.path.join(path, r) for r in _walk_rel(path)] if os.path.isdir(path) else [path]
        for f in files:
            if not f.endswith(".md"):
                continue
            try:
                text = read(f)
            except (UnicodeDecodeError, OSError):
                continue
            for line in text.splitlines():
                if line.split(":", 1)[0] not in BLOCKING_KEYS:
                    continue
                for tok in TOKEN_RE.findall(line):
                    found.setdefault(tok, []).append(f)
    return {k: sorted(set(v)) for k, v in found.items()}


def _fill_text(text, values, delete):
    """`text` with apply_placeholders' fills and deletes applied, line by line."""
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        key = line.split(":", 1)[0]
        if key not in BLOCKING_KEYS:
            # body line: fill the allow-listed tokens only, and never delete
            new = line
            for tok in RETIRED_MODEL_TOKENS:
                val = values.get(tok)
                if val and tok in new:
                    new = new.replace(tok, val)
            lines[i] = new
            continue
        new = line
        for tok, val in values.items():
            if tok in new:
                new = new.replace(tok, val)
        for tok in delete:
            if tok in new:
                # take the token and exactly one adjacent separator
                new = re.sub(r",\s*" + re.escape(tok), "", new)
                new = re.sub(re.escape(tok) + r"\s*,\s*", "", new)
                new = new.replace(tok, "")
        lines[i] = new
    return "".join(lines)


def apply_placeholders(paths, values, delete):
    """Fill or delete blocking tokens in the three frontmatter keys, plus a narrow body fill.

    Deleting a token from a `tools:` list must take its comma with it, or the list is
    left with a dangling separator. Deleting is restricted to the blocking keys, and so
    is filling -- with one exception: the tokens in RETIRED_MODEL_TOKENS are filled
    anywhere in the file, from `values` only, which only an older install still records.
    Every other prose placeholder survives untouched, and nothing outside the blocking
    keys is ever deleted.
    """
    changed = []
    for path in paths:
        files = [os.path.join(path, r) for r in _walk_rel(path)] if os.path.isdir(path) else [path]
        for f in files:
            if not f.endswith(".md"):
                continue
            try:
                text = read(f)
            except (UnicodeDecodeError, OSError):
                continue
            new = _fill_text(text, values, delete)
            if new != text:
                with open(f, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(new)
                changed.append(f)
    return changed


# ---------------------------------------------------------------------------
# MCP server detection
# ---------------------------------------------------------------------------

# The mcpServers key a memory server registers under. Forgetful is the one this
# playbook documents and fills in for; the rest are here so a machine that runs a
# different memory server is detected rather than silently treated as bare.
MEMORY_SERVER_KEYS = ("forgetful", "memory", "mem0", "basic-memory", "openmemory")

# Tracker MCPs, by registered key. `tracker` used to be the ONLY key looked for,
# but the repo's own templates/mcp/project.mcp.json.snippet names the server
# `gitlab` — follow the shipped snippet and the tracker token was deleted from
TRACKER_SERVER_KEYS = ("tracker", "gitlab", "jira", "atlassian", "linear", "youtrack")

# Forgetful's wrapper trio. Every operation dispatches through
# execute_forgetful_tool(tool_name, arguments) — there are no per-operation tools,
# so this same list is the correct answer for READ and for WRITE both. See
# templates/skills/memory-schema/forgetful.SKILL.md.
FORGETFUL_TOOLS = (
    "mcp__forgetful__execute_forgetful_tool",
    "mcp__forgetful__discover_forgetful_tools",
    "mcp__forgetful__how_to_use_forgetful_tool",
)


def _connector_prefix(name):
    """The tool prefix for a claude.ai connector, DERIVED from its recorded name.

    Runs of non-alphanumeric characters collapse to a single underscore and the
    case is kept exactly as recorded. Checked against the connectors live on the
    machine this was written on:

        claude.ai Google Calendar          -> mcp__claude_ai_Google_Calendar__
        claude.ai Booking.com              -> mcp__claude_ai_Booking_com__
        claude.ai Interactive Brokers (IBKR)
                                           -> mcp__claude_ai_Interactive_Brokers_IBKR__

    Derived rather than hardcoded because the case is the server's, not ours: a
    lower-case "claude.ai forgetful" is mcp__claude_ai_forgetful__, and guessing
    the capitalisation is exactly how a tools: entry ends up unresolvable — the
    silent failure this whole gate exists to remove.
    """
    return "mcp__%s__" % re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")


def _installed_plugins(home, evidence):
    """(name, file) for each plugin Claude Code records as installed and not disabled.

    The name is the plugin half of its `name@marketplace` key. A plugin switched off
    under enabledPlugins in ~/.claude/settings.json is left out: its tools are gone,
    so counting it would hand the agents a prefix that resolves to nothing.
    """
    path = os.path.join(home, ".claude", "plugins", "installed_plugins.json")
    try:
        data = load_json(path)
    except json.JSONDecodeError:
        evidence.append({"where": path, "found": "unparseable JSON — ignored"})
        return []
    installed = data.get("plugins") if isinstance(data, dict) else None
    if not isinstance(installed, dict):
        return []
    try:
        settings = load_json(os.path.join(home, ".claude", "settings.json"))
    except json.JSONDecodeError:
        settings = {}
    enabled = settings.get("enabledPlugins") if isinstance(settings, dict) else None
    if not isinstance(enabled, dict):
        enabled = {}
    return [(key.split("@", 1)[0], path) for key in installed
            if isinstance(key, str) and enabled.get(key) is not False]


def _server_scan(home, cwd, keys, plugin_terms=(), connectors=True):
    """Look for any of `keys` under mcpServers, in the four places a server lives.

    Returns the evidence to show the user, plus which keys were found where. The
    caller decides what that means — this reports, it does not judge.
    """
    evidence, registered, plugins, connected = [], [], [], []
    home_json = os.path.join(home, ".claude.json")

    for path in (home_json, os.path.join(cwd, ".mcp.json")):
        try:
            data = load_json(path)
        except json.JSONDecodeError:
            evidence.append({"where": path, "found": "unparseable JSON — ignored"})
            continue
        if not isinstance(data, dict):
            continue
        servers = data.get("mcpServers") or {}
        if not isinstance(servers, dict):
            continue
        for key in keys:
            if key in servers:
                evidence.append({"where": path, "found": "mcpServers.%s" % key})
                if key not in registered:
                    registered.append(key)

        # A claude.ai connector is the FOURTH route, and the one that broke this:
        # it never lands under mcpServers at all, only in this list, so a machine
        # whose mcpServers is empty because the user connects everything this way
        # read as bare and the gate refused it. Only ~/.claude.json carries the
        # key — it is account state, not project state.
        if connectors and path == home_json:
            for name in data.get("claudeAiMcpEverConnected") or []:
                if not isinstance(name, str):
                    continue
                hit = next((k for k in keys if k in name.lower()), None)
                if hit is None or any(c["key"] == hit for c in connected):
                    continue
                # "ever connected" is the literal name of the key and the literal
                # truth of it: it is a history, not a live roster. Saying "found"
                # flatly would claim more than the file supports.
                evidence.append({
                    "where": path,
                    "found": "claude.ai connector %s — ever connected, "
                             "may not be active now" % name,
                })
                connected.append({"key": hit, "name": name,
                                  "prefix": _connector_prefix(name)})

    # A plugin install leaves state under ~/.claude/plugins rather than in any
    # mcpServers block, so a plugin-installed server is invisible to the scan above.
    # Only installed_plugins.json says what is INSTALLED. The rest of that folder is
    # marketplace clones and caches, which hold every plugin the marketplace lists and
    # outlive an uninstall: walking it for file names read an uninstalled serena as
    # route A, and a security plugin's test file named *memory* as a memory server.
    if plugin_terms:
        for name, where in _installed_plugins(home, evidence):
            hit = next((t for t in plugin_terms if t in name.lower()), None)
            if hit is None:
                continue
            evidence.append({"where": where, "found": "%s plugin installed (%s)" % (hit, name)})
            if hit not in plugins:
                plugins.append(hit)

    return {"evidence": evidence, "registered": registered, "plugins": plugins,
            "connectors": connected}


def serena_detect(home, cwd, claude_home=None):
    """Work out which Serena route this machine is on, and show the evidence.

    A wrong prefix fails SILENTLY: in a `tools:` list with other working entries, an
    unresolvable name is stripped at launch and the agent runs on without its code
    tools. (Only a list where NOTHING resolves is refused, and only since v2.1.208.)
    So this reports what it found rather than deciding quietly, and install.sh lets
    the user override.
    """
    # connectors=False, deliberately, and this is the asymmetry with memory_detect
    # that #105 asks to be stated rather than left implicit. Serena is a local
    # process that has to read the working tree; a claude.ai connector is a remote
    # HTTP service that cannot. So there is no such thing as Serena-as-a-connector
    # to detect, and inventing a third route for it would mean shipping a prefix
    # nobody can ever be on. Were it accepted here it would be worse than useless:
    # route would stay None, the gate would pass on the connector evidence, and
    # the stage would then suggest B — mcp__serena__ — which is the wrong prefix,
    # silently. Memory has no equivalent objection, which is why it takes the
    # fourth route and this does not.
    scan = _server_scan(home, cwd, ("serena",), ("serena",), connectors=False)
    # Plugin evidence wins: it is route A, and it is checked last for that reason.
    route = "A" if scan["plugins"] else ("B" if scan["registered"] else None)
    # A repo map is route C's own evidence, and only a map makes it C: route C is
    # opt-in, so with no map the result is the A/B answer above.
    repo_map = os.path.join(claude_home or os.path.join(home, ".claude"), "serena-repos.json")
    if os.path.isfile(repo_map):
        scan["evidence"].append({"where": repo_map, "found": "route C repo map"})
        route = "C"
    return {"route": route, "evidence": scan["evidence"]}


# Route C. Each repo's read server listens on its port and its edit server on port +
# SERENA_EDIT_OFFSET; the kit's EDIT_OFFSET in templates/serena/serena_route.py is the
# same number, and RC2 fails if the two drift.
SERENA_EDIT_OFFSET = 10
SERENA_FIRST_PORT = 9121
SERENA_LAST_PORT = 9620


def _fwd(path):
    return os.path.abspath(path).replace("\\", "/")


def _same_dir(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def _repo_key(name, taken):
    """A map key for a folder name: lower-case, every run of other characters one dash."""
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "repo"
    key, n = base, 1
    while key in taken:
        n += 1
        key = "%s-%d" % (base, n)
    return key


def _port_binds(port):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def _free_port(taken):
    """The lowest port p where p and p + offset are both unused by `taken` and both bind."""
    for p in range(SERENA_FIRST_PORT, SERENA_LAST_PORT + 1):
        pair = {p, p + SERENA_EDIT_OFFSET}
        if pair & taken:
            continue
        if _port_binds(p) and _port_binds(p + SERENA_EDIT_OFFSET):
            return p
    return None


def _append_repos(text, entries):
    """`text` with `entries` added at the end of its top-level "repos" object, and every
    other byte left where it was. None when there is no such object to append to."""
    depth, last, start, i = 0, None, None, 0
    while i < len(text):
        c = text[i]
        if c == '"':
            j = i + 1
            while j < len(text) and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            if depth == 1:
                last = text[i + 1:j]
            i = j + 1
            continue
        if c in "{[":
            depth += 1
            if c == "{" and depth == 2 and last == "repos" and start is None:
                start = i
        elif c in "}]":
            if c == "}" and depth == 2 and start is not None:
                end = len(text[:i].rstrip())
                m = re.search(r'\n([ \t]*)"', text[start:i])
                sep = "\n" + m.group(1) if m else " "
                first = text[end - 1] == "{"
                add = ""
                for e in entries:
                    add += ("" if first else ",") + sep + json.dumps(e["key"]) + ": " \
                        + json.dumps({"path": e["path"], "port": e["port"]})
                    first = False
                return text[:end] + add + text[end:]
            depth -= 1
        i += 1
    return None


def serena_discover(claude_home, scan_dir, out_path, exclude=None):
    """Fill in route C's repo map from the git repos in `scan_dir`.

    A child of `scan_dir` counts when it holds a `.git` entry, folder or file
    (a worktree or submodule); `exclude` (the playbook clone) never does. With no map
    yet, the repos found are written to `out_path`. With a map, a repo found that it
    does not already name is appended to a copy of it at `out_path`, and nothing the
    user wrote is changed; with nothing new, `out_path` is the map byte for byte.
    `out_path` is never the claude home: install.sh copies it there only at install
    time, so a run stopped before then leaves no map behind.
    """
    map_path = os.path.join(claude_home, "serena-repos.json")
    existing, raw = None, b""
    if os.path.isfile(map_path):
        with open(map_path, "rb") as fh:
            raw = fh.read()
        try:
            existing = json.loads(raw.decode("utf-8"))["repos"]
            if not isinstance(existing, dict):
                raise ValueError("repos is not an object")
        except (ValueError, KeyError, TypeError, UnicodeDecodeError) as e:
            return {"status": "invalid", "path": _fwd(map_path), "error": str(e)}
    taken_keys = set(existing or {})
    taken_paths, taken_ports = [], set()
    for repo in (existing or {}).values():
        if not isinstance(repo, dict):
            continue
        if isinstance(repo.get("path"), str) and repo["path"].strip():
            taken_paths.append(repo["path"])
        if isinstance(repo.get("port"), int):
            taken_ports |= {repo["port"], repo["port"] + SERENA_EDIT_OFFSET}

    found = []
    names = sorted(os.listdir(scan_dir)) if os.path.isdir(scan_dir) else []
    for name in names:
        full = os.path.join(scan_dir, name)
        if not os.path.isdir(full) or not os.path.exists(os.path.join(full, ".git")):
            continue
        if exclude and os.path.isdir(exclude) and _same_dir(full, exclude):
            continue
        if any(os.path.isdir(p) and _same_dir(full, p) for p in taken_paths):
            continue
        port = _free_port(taken_ports)
        if port is None:
            return {"status": "no-ports", "first": SERENA_FIRST_PORT, "last": SERENA_LAST_PORT}
        key = _repo_key(name, taken_keys)
        taken_keys.add(key)
        taken_ports |= {port, port + SERENA_EDIT_OFFSET}
        found.append({"key": key, "path": _fwd(full), "port": port,
                      "edit_port": port + SERENA_EDIT_OFFSET})

    if existing is None:
        if not found:
            return {"status": "none", "searched": _fwd(scan_dir)}
        data = {"repos": {e["key"]: {"path": e["path"], "port": e["port"]} for e in found}}
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, indent=2)
            fh.write("\n")
        return {"status": "found", "searched": _fwd(scan_dir), "repos": found}

    text = raw.decode("utf-8")
    if found:
        text = _append_repos(text, found)
        if text is None:
            return {"status": "invalid", "path": _fwd(map_path), "error": "no repos object to add to"}
    with open(out_path, "wb") as fh:
        fh.write(text.encode("utf-8") if found else raw)
    return {"status": "kept", "path": _fwd(map_path), "searched": _fwd(scan_dir),
            "repos": list(existing), "added": found}


def memory_detect(home, cwd):
    """Is a semantic-memory MCP server on this machine, and which one?

    Memory is pillar 2, and the agents that declare memory tools lose them silently
    without one, so install.sh gates on this the way it gates on Serena. `suggest` is
    the pre-filled answer the prompt offers, which is why Enter can stop meaning
    "delete the tool grant". The count is derived in tests/test-docs.sh, never here.
    """
    scan = _server_scan(home, cwd, MEMORY_SERVER_KEYS, MEMORY_SERVER_KEYS)
    found = scan["registered"] + [p for p in scan["plugins"] if p not in scan["registered"]]
    # Connectors come last on purpose. A live registration outranks a list that
    # only says the server was connected at some point, so a machine with both
    # gets the registered answer and the registered prefix.
    live = list(found)
    found += [c["key"] for c in scan["connectors"] if c["key"] not in found]
    server = found[0] if found else None

    # The prefix is half the fix and has to land with the other half. Detecting a
    # connector and then pre-filling mcp__forgetful__ would swap one silent
    # failure for another: the gate would pass and the names still would not
    # resolve. The tool SUFFIXES are the server's own and do not change with the
    # route — only the prefix does.
    conn = next((c for c in scan["connectors"] if c["key"] == server), None)
    via = conn if conn is not None and server not in live else None
    prefix = via["prefix"] if via is not None else "mcp__forgetful__"
    return {
        "server": server,
        "found": found,
        "evidence": scan["evidence"],
        # Named so install.sh can warn that a history is not a live connection.
        "connector": via["name"] if via is not None else "",
        "prefix": prefix if server == "forgetful" else "",
        # Only Forgetful ships a documented tool list in this repo. For anything
        # else the user types their own names — but the prompt still never
        # defaults to deleting them.
        "suggest": ", ".join(t.replace("mcp__forgetful__", prefix)
                             for t in FORGETFUL_TOOLS) if server == "forgetful" else "",
        # Forgetful dispatches reads and writes through ONE tool, so granting read
        # grants write. Agents that rest their scope on the split need to be told.
        "one_tool_does_both": server == "forgetful",
        # The names this scan looks for, so the refusal can print them instead of
        # keeping its own copy.
        "keys": list(MEMORY_SERVER_KEYS),
    }


def tracker_detect(home, cwd):
    """Is a tracker MCP registered, under any of the keys a tracker uses?"""
    scan = _server_scan(home, cwd, TRACKER_SERVER_KEYS)
    # Connectors count here too, and for a stronger reason than symmetry: several
    # trackers this repo names — GitHub, Linear, Jira — are offered as claude.ai
    # connectors, so a connector is a LIKELIER route for a tracker than for a
    # memory server. Ignoring them while still collecting their evidence was the
    # worst of both: the fourth-route blindness this branch fixed for memory, left
    # live for tracker, and the tracker blank silently deleted from every agent
    # that has one. This makes no claim about tool NAMES — unlike memory, the
    # stage asks the user to read them off /mcp — so there is no prefix to derive.
    registered = scan["registered"]
    found = registered + [c["key"] for c in scan["connectors"] if c["key"] not in registered]
    return {
        "server": found[0] if found else None,
        "found": found,
        "evidence": scan["evidence"],
    }


# ---------------------------------------------------------------------------
# Tracker routes — what the CHOSEN adapter actually needs
# ---------------------------------------------------------------------------
# `~/.claude/tracker.md` is one file with four possible bodies, and they do not
# reach a tracker the same way. Two drive a command-line tool, one drives an MCP
# server, one reads markdown off the disk. Everything that has to answer "was this
# blank supposed to be filled in?" reads the answer from here, so it lives in ONE
# place rather than being re-derived by each caller.
#
#   shell — what `<tracker-shell-tools>` is filled with. @ticket-analyzer is the
#           only agent declaring `<tracker-read-tools>` that grants no Bash of its
#           own, so on a CLI adapter it is the only one the delete actually
#           disables — and it is the one that runs FIRST.
#           @poster holds no shell of its own either: on a CLI adapter it posts
#           through this same grant.
#   mcp   — whether `<tracker-read-tools>` has anything to be filled in WITH.
#   write — what `<tracker-write-tools>` is filled with: the tool @poster WRITES the
#           tracker with, beyond its shell. Only local-markdown has one (Edit — a
#           tracker write there is a file edit). "" deletes the token: a CLI adapter
#           posts through the shell, and on an MCP adapter the hook refuses every
#           subagent MCP write, so @poster hands its text back instead.
#
# Edit HERE when an adapter is added. The keys are the tracker unit ids, i.e. the
# file names under templates/trackers/ without the .md.
TRACKER_ROUTES = {
    "github":         {"shell": "Bash", "mcp": False, "write": ""},      # drives `gh`
    "gitlab-shape":   {"shell": "Bash", "mcp": False, "write": ""},      # a shape, written around `glab`
    "jira":           {"shell": "",     "mcp": True,  "write": ""},      # an MCP server
    "local-markdown": {"shell": "",     "mcp": False, "write": "Edit"},  # files on disk — Read/Glob ARE the tracker
}

# No adapter chosen at all — the "decide later" escape adds no tracker: line, so
# this is what reaches the audit there.
#
# mcp=True matters in exactly one case: a tracker server IS registered and the
# token was deleted anyway. With no server the audit already calls the delete
# not-applicable on the `not tracker_server` half of the test below, whichever way
# this flag goes. So the rule here is narrower than "we cannot say": with no
# adapter we cannot rule out that the registered server was the tracker, and a
# delete against a server we might have named is the loss worth reporting.
#
# shell="" is the safe half: no adapter means nothing is known to need a CLI, and
# claiming a shell was owed would invent a loss rather than miss one.
#
# write="" for the same reason: no adapter means no file edit is known to be owed.
TRACKER_ROUTE_UNKNOWN = {"shell": "", "mcp": True, "write": ""}


def tracker_route(adapter):
    """How the chosen tracker adapter is reached — see TRACKER_ROUTES."""
    return dict(TRACKER_ROUTES.get((adapter or "").strip()) or TRACKER_ROUTE_UNKNOWN)


# ---------------------------------------------------------------------------
# Grant audit — presence, not absence
# ---------------------------------------------------------------------------
# verify_stage's original check greps for blanks that are STILL THERE. A deleted
# token is not a remaining token, so it printed "nothing left unfilled" over an
# install where the whole pipeline had lost memory access. "Nothing is unfilled"
# and "the tools are there" are different claims; this function makes the second.

# Which capability a placeholder token stands for. A file that declared the token
# is a file that is supposed to end up with that capability.
GRANT_TOKENS = {
    "<memory-read-tools>": "memory",
    "<memory-write-tools>": "memory",
    "<tracker-read-tools>": "tracker",
    # The shell an agent needs when the adapter is a CLI rather than a server.
    # Same capability, different half of it: naming a tracker tool is no use to an
    # agent that has no way to run `gh`.
    "<tracker-shell-tools>": "tracker",
    # What @poster writes the tracker with beyond its shell (TRACKER_ROUTES "write").
    "<tracker-write-tools>": "tracker",
}


# ---------------------------------------------------------------------------
# The placeholder contract — what a recorded answer MEANS
# ---------------------------------------------------------------------------
# `update` is non-interactive: it replays the answers recorded at install time.
# That is right for as long as the question still means what it meant then, and
# wrong the moment the playbook changes what an answer stands for. #105 changed
# exactly that — a bare Enter at the memory prompts used to DELETE the tools and
# now fills them in — so every install predating it carries a recorded "delete"
# that was never a decision, and replays it onto every file, forever.
#
# Bump PLACEHOLDER_CONTRACT when the MEANING of an existing answer changes.
# Do NOT bump it because a token was added or removed. A token set cannot express
# this at all: #105 added no token and removed none, so anything derived from the
# template tree is stable across the exact change this exists to catch.
#
# CONTRACT_SUSPECT names, per bump, the recorded answers that bump invalidated.
# The gate is "a recorded delete that a bump invalidated" — never "the recorded
# number is lower than the current one". A bare version compare would also
# condemn a <tracker-read-tools> delete that was correct (the github adapter, or
# no tracker MCP registered, both delete it on purpose — install.sh:1094-1097 and
# :1106-1110), which is a permanent false stop no user could ever clear.
PLACEHOLDER_CONTRACT = 2

CONTRACT_SUSPECT = {
    # 2 — #105: Enter at the two memory prompts used to mean "remove the tools".
    #     A recorded delete for either is an accident, not an answer.
    2: ["<memory-read-tools>", "<memory-write-tools>"],
}

# What to TELL the user, per bump. Kept beside the table so that bumping the
# contract stays one edit in one file — install.sh prints whatever it is given
# here rather than carrying its own copy of the explanation.
CONTRACT_WHY = {
    2: ["Pressing Enter at that question used to REMOVE the tools. It now fills",
        "them in — so what was recorded was never a decision you made."],
}

# One bump, three places: the constant, the suspect list and the explanation. Tie
# them together here rather than trusting three edits to stay in step, because the
# drift is not survivable. A suspect key ABOVE the constant arms a stop for an
# answer nobody has been asked about yet — and re-running the installer records the
# current contract, which is still below that key, so the stop it arms can never be
# cleared. That is precisely the unclearable false stop CONTRACT_SUSPECT exists to
# prevent, reintroduced by a forgotten line.
for _bump in CONTRACT_SUSPECT:
    if _bump > PLACEHOLDER_CONTRACT:
        raise RuntimeError(
            "CONTRACT_SUSPECT names bump %d but PLACEHOLDER_CONTRACT is %d — bump the "
            "constant too, or the stop this arms can never be cleared"
            % (_bump, PLACEHOLDER_CONTRACT))
_unexplained = sorted(set(CONTRACT_WHY) - set(CONTRACT_SUSPECT))
if _unexplained:
    raise RuntimeError(
        "CONTRACT_WHY explains bump(s) %s that name no suspect answer" % _unexplained)


def _tools_line(text):
    """The `tools:` frontmatter line of an agent file, or None."""
    for line in text.splitlines():
        if line.split(":", 1)[0] == "tools":
            return line
    return None


def lost_fills(tpl_line, got_line, values):
    """Tokens the template declared, with a RECORDED value, whose fill is gone.

    One definition of "this file lost a grant it was supposed to have", used by
    the audit that REPORTS the loss and by the install plan that REPAIRS it. Two
    definitions would eventually disagree, and the one that disagreed quietly
    would be the planner's.

    Compared on the FIRST name in the answer. A whole-list match is too brittle:
    nothing promises the installed line kept the answer's order, or that a later
    edit did not reorder it.

    A token with NO recorded value is deliberately NOT returned. There was never
    a fill to lose, so it is a different finding: audit_grants still reports it,
    but a planner has nothing to replay and must not rewrite the file over it.
    """
    lost = []
    for tok in sorted(GRANT_TOKENS):
        if tok not in tpl_line:
            continue
        first = (values.get(tok) or "").split(",")[0].strip()
        if first and first not in got_line:
            lost.append(tok)
    return lost


def audit_grants(spec_path, templates_agents, installed_agents,
                 adapter="", tracker_server=""):
    """Which installed agents are missing a capability their template declared.

    Reads the template to learn what each agent is SUPPOSED to have, and the
    installed copy to see what it actually got. Serena is not a placeholder, so it
    is checked by substring; memory and tracker are checked against the answers
    actually recorded, which is the only way to tell a deliberate delete from a
    filled-in grant that happens to be named something unexpected.

    A delete is not always a loss. For two of the tracker routes there was never
    anything to fill in: the github adapter drives `gh` from the shell and
    registers no MCP server, and local-markdown reads files off the disk. Deleting
    the token there is the CORRECT answer, so counting it as a lost grant paints a
    correct install red — which teaches the reader to ignore the check. That is a
    third state beside present and lost, and only *lost* may go red.

    `adapter` is the chosen tracker unit id and `tracker_server` the name of a
    registered tracker MCP, or "" for neither. Both default to empty, which is the
    cautious reading: no adapter and no server means a delete is still judged a
    loss rather than waved through.
    """
    try:
        spec = json.loads(read(spec_path))
    except (OSError, ValueError):
        spec = {}
    deleted = set(spec.get("delete") or [])

    # Which tokens this install had nothing to fill in. Derived from the route
    # rather than recorded at answer time on purpose: an install that predates the
    # token recorded no answer for it, and a rule that reads the manifest would
    # need a migration to say anything about those.
    route = tracker_route(adapter)
    not_applicable = set()
    if not route["shell"]:
        not_applicable.add("<tracker-shell-tools>")
    if not route["mcp"] or not (tracker_server or "").strip():
        not_applicable.add("<tracker-read-tools>")
    if not route["write"]:
        not_applicable.add("<tracker-write-tools>")

    rows, missing = [], {"memory": [], "tracker": [], "serena": []}
    if not os.path.isdir(templates_agents):
        return {"agents": [], "missing": missing, "checked": 0,
                "not_applicable": sorted(not_applicable)}

    for fn in sorted(os.listdir(templates_agents)):
        if not fn.endswith(".md") or fn in SKIP_NAMES:
            continue
        inst = os.path.join(installed_agents, fn)
        if not os.path.exists(inst):
            continue
        try:
            tpl_line = _tools_line(read(os.path.join(templates_agents, fn)))
            got_line = _tools_line(read(inst))
        except (OSError, UnicodeDecodeError):
            continue
        if tpl_line is None or got_line is None:
            continue

        values = spec.get("values") or {}
        gone = set(lost_fills(tpl_line, got_line, values))
        name, lost = fn[:-3], []
        for tok, kind in sorted(GRANT_TOKENS.items()):
            if tok not in tpl_line or kind in lost:
                continue
            if tok in deleted:
                if tok not in not_applicable:
                    lost.append(kind)      # deleted although the route could fill it
                continue
            # Filled, but did the fill survive into the installed file? That is
            # lost_fills' question. Never asked for, either — no recorded answer
            # at all is a loss this check reports and the planner cannot repair,
            # which is why it is tested here and not inside lost_fills.
            first = (values.get(tok) or "").split(",")[0].strip()
            if not first or tok in gone:
                lost.append(kind)
        if "serena" in tpl_line and "serena" not in got_line:
            lost.append("serena")

        if lost:
            rows.append({"agent": name, "missing": sorted(lost)})
            for kind in lost:
                missing[kind].append(name)

    return {"agents": rows, "missing": missing,
            "not_applicable": sorted(not_applicable),
            "checked": len([f for f in os.listdir(templates_agents)
                            if f.endswith(".md") and f not in SKIP_NAMES])}


def contract_check(manifest_path):
    """Recorded answers that this installer's contract has since invalidated.

    Reads the stamp the answers were recorded under. Absent means the install
    predates stamping altogether, i.e. 0, which makes every bump apply to it.

    Only a recorded DELETE can go stale. A filled-in value is still that user's
    own answer whatever the default later became; a delete under rules where the
    delete was the accident is not an answer at all.
    """
    try:
        manifest = json.loads(read(manifest_path))
    except (OSError, ValueError):
        manifest = {}
    ph = ((manifest.get("config") or {}).get("placeholders")) or {}

    recorded = ph.get("contract")
    if not isinstance(recorded, int) or isinstance(recorded, bool):
        recorded = 0
    deleted = set(ph.get("delete") or [])

    suspect, why = set(), []
    for bump in sorted(CONTRACT_SUSPECT):
        if bump > recorded:
            hit = set(CONTRACT_SUSPECT[bump]) & deleted
            if hit:
                suspect |= hit
                why.extend(CONTRACT_WHY.get(bump) or [])

    stale = sorted(suspect)
    return {
        "recorded": recorded,
        "current": PLACEHOLDER_CONTRACT,
        "stale": stale,
        "answers": {tok: "deleted" for tok in stale},
        "why": why,
    }


def rewrite_serena(paths, prefix_to):
    """Rewrite the Serena tool prefix across installed files."""
    changed = []
    for path in paths:
        files = [os.path.join(path, r) for r in _walk_rel(path)] if os.path.isdir(path) else [path]
        for f in files:
            try:
                text = read(f)
            except (UnicodeDecodeError, OSError):
                continue
            if "mcp__serena__" not in text:
                continue
            with open(f, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text.replace("mcp__serena__", prefix_to))
            changed.append(f)
    return changed


SERENA_TOOL_RE = re.compile(r"^mcp__serena(?:-[a-z0-9][a-z0-9-]*)?__([A-Za-z0-9_]+)$")
# The frontmatter keys route C owns outright: rebuilt from the wiring on every run, so a
# repo taken out of the map leaves nothing behind.
SERENA_OWNED_RE = re.compile(r"^(mcpServers|disallowedTools):")


def serena_wiring(map_path, profiles_path):
    """The snapshot route C wiring is built from, and recorded so `update`, `list` and
    `remove` can rebuild exactly what was written: the repos in map order, with both
    ports, and the profile tool sets. A list, not a dict, so the order survives the
    manifest's sort_keys."""
    with open(map_path, encoding="utf-8") as fh:
        repos = json.load(fh)["repos"]
    with open(profiles_path, encoding="utf-8") as fh:
        prof = json.load(fh)
    return {
        "repos": [{"key": k, "port": r["port"], "edit_port": r["port"] + SERENA_EDIT_OFFSET}
                  for k, r in repos.items()],
        "all_tools": list(prof["all_tools"]),
        "read": list(prof["read"]),
        "edit": list(prof["edit"]),
    }


def _wire_text(text, wiring):
    """One agent file's text as route C wiring leaves it, or `text` unchanged when its
    frontmatter `tools:` holds no Serena tool.

    tools: keeps every non-Serena tool in order, then mcp__serena-<key>__<verb> for every
    repo x every Serena verb the agent held (under any key, on a re-run), minus
    activate_project, which a single-project server does not have. mcpServers: gives
    one http server per repo, on its edit port when the agent holds an edit-only verb.
    disallowedTools: is every repo x every other Serena tool. The body's mcp__serena__
    becomes mcp__serena-<key>__, with <key> left for the reader to fill.
    """
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        return text
    close = next((i for i in range(1, len(lines)) if lines[i].rstrip("\r") == "---"), None)
    if close is None:
        return text
    fm = lines[1:close]
    ti = next((i for i, l in enumerate(fm) if l.startswith("tools:")), None)
    if ti is None:
        return text
    entries = [t.strip() for t in fm[ti][len("tools:"):].split(",") if t.strip()]
    base, other = [], []
    for t in entries:
        m = SERENA_TOOL_RE.match(t)
        if not m:
            other.append(t)
        elif m.group(1) != "activate_project" and m.group(1) not in base:
            base.append(m.group(1))
    if not base:
        return text
    repos = wiring["repos"]
    edit = bool(set(base) & (set(wiring["edit"]) - set(wiring["read"])))
    tools = other + ["mcp__serena-%s__%s" % (r["key"], t) for r in repos for t in base]
    denied = ["mcp__serena-%s__%s" % (r["key"], t)
              for r in repos for t in wiring["all_tools"] if t not in base]
    kept, owned = [], False
    for i, line in enumerate(fm):
        if i == ti:
            kept.append("tools: " + ", ".join(tools))
            continue
        if SERENA_OWNED_RE.match(line):
            owned = True
            continue
        if owned and line[:1] in (" ", "\t", "-"):
            continue
        owned = False
        kept.append(line)
    kept.append("mcpServers:")
    for r in repos:
        kept += ["  - serena-%s:" % r["key"], "      type: http",
                 "      url: http://127.0.0.1:%d/mcp" % (r["edit_port"] if edit else r["port"])]
    kept.append("disallowedTools: " + ", ".join(denied))
    out_text = "\n".join([lines[0]] + kept + lines[close:])
    return out_text.replace("mcp__serena__", "mcp__serena-<key>__")


def wire_route_c(paths, wiring):
    """Give every Serena agent under `paths` route C's per-repo servers and tools.
    Written LF; returns the files that changed."""
    changed = []
    for path in paths:
        files = [os.path.join(path, r) for r in _walk_rel(path)] if os.path.isdir(path) else [path]
        for f in files:
            if not f.endswith(".md"):
                continue
            try:
                text = read(f)
            except (UnicodeDecodeError, OSError):
                continue
            new = _wire_text(text, wiring)
            if new == text:
                continue
            with open(f, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(new)
            changed.append(f)
    return changed


# ---------------------------------------------------------------------------
# shared JSON: additive merge, and the exact reverse of it
# ---------------------------------------------------------------------------

def merge_json(target, additions):
    """Merge `additions` into the JSON at `target`, additively and never destructively.

    Three outcomes per key, and only the first one writes:
      * key absent            -> added, and recorded so remove can take it back out
      * key present, equal    -> already there, nothing to do, nothing recorded
      * key present, differs  -> the user's value is LEFT ALONE and reported as a
                                 conflict with the edit they would have to make

    Hook arrays merge entry-by-entry on the same rule: a matcher block that is already
    there is extended with the individual hook commands it is missing, never replaced.

    An object whose every value is an object (`modelSettings`, keyed by model id, which
    an older installer wrote and remove still takes back) is a collection other writers
    add members to. It is merged member by member even when absent, so the record names
    each member, never the collection, and remove cannot take a member someone else
    added. Each member's value is recorded under "values",
    so remove can tell a member still as we wrote it from one the user has since edited.
    """
    original = load_json(target)
    if not isinstance(original, dict):
        raise SystemExit("refusing to merge into %s: top level is not an object" % target)

    added = []       # json-pointer-ish paths this run created
    values = {}      # "/"-joined path -> the value written, for collection members
    conflicts = []

    def walk(dst, src, path):
        members = bool(path) and _is_collection(src)
        for key, val in src.items():
            here = path + [key]
            if key not in dst and _is_collection(val):
                dst[key] = {}
                walk(dst[key], val, here)
            elif key not in dst:
                dst[key] = val
                added.append(here)
                if members:
                    values["/".join(str(p) for p in here)] = val
            elif isinstance(dst[key], dict) and isinstance(val, dict):
                walk(dst[key], val, here)
            elif isinstance(dst[key], list) and isinstance(val, list):
                _merge_list(dst[key], val, here, added)
            elif dst[key] != val:
                conflicts.append({
                    "path": "/".join(str(p) for p in here),
                    "yours": dst[key],
                    "ours": val,
                })

    def _merge_list(dst, src, path, added):
        for item in src:
            match = _find_matcher(dst, item)
            if match is None:
                dst.append(item)
                added.append(path + [_ident(item)])
                continue
            # same matcher: add only the individual hook commands that are missing
            if isinstance(item, dict) and isinstance(item.get("hooks"), list):
                existing = match.setdefault("hooks", [])
                have = {json.dumps(h, sort_keys=True) for h in existing}
                for h in item["hooks"]:
                    if json.dumps(h, sort_keys=True) not in have:
                        existing.append(h)
                        # The literal "hooks" step matters: the command lives at
                        # block["hooks"][i], and a path that jumps straight from the
                        # matcher to the command lands on the block dict at removal
                        # time and silently takes nothing back out.
                        added.append(path + [_ident(item), "hooks", _ident(h)])

    walk(original, additions, [])
    save_json(target, original)
    return {"added": added, "values": values, "conflicts": conflicts, "target": target}


def _is_collection(obj):
    """A non-empty object whose every value is an object: a keyed set of members."""
    return isinstance(obj, dict) and bool(obj) and all(isinstance(v, dict) for v in obj.values())


def _ident(item):
    """A stable identity for a list entry, used to record and later remove it."""
    if isinstance(item, dict):
        if "matcher" in item:
            return "matcher=" + str(item["matcher"])
        if "command" in item:
            return "command=" + str(item["command"])
    return json.dumps(item, sort_keys=True)


def _find_matcher(lst, item):
    if not isinstance(item, dict):
        return None
    want = item.get("matcher")
    for cand in lst:
        if not isinstance(cand, dict):
            continue
        # A block with no matcher identifies only as its whole self: merging ours into
        # a user's matcherless block would record a path remove can never find.
        if want is None:
            if cand == item:
                return cand
        elif cand.get("matcher") == want:
            return cand
    return None


def unmerge_json(target, record):
    """Undo exactly the additions in `record`, and nothing else.

    Anything the user added later, or changed, stays. A path whose written value is in
    record["values"] and no longer matches it is left in place and returned under
    "kept" — that is a user edit wearing our key name.
    """
    data = load_json(target)
    removed, kept = [], []
    wrote = record.get("values") or {}

    for path in sorted(record.get("added", []), key=len, reverse=True):
        node = data
        parents = []
        ok = True
        for part in path[:-1]:
            nxt = _descend(node, part)
            if nxt is None:
                ok = False
                break
            parents.append((node, part))
            node = nxt
        if not ok:
            continue
        leaf = path[-1]
        name = "/".join(str(p) for p in path)
        if isinstance(node, dict):
            if leaf in node:
                if name in wrote and node[leaf] != wrote[name]:
                    kept.append(name)
                    continue
                del node[leaf]
                removed.append(name)
        elif isinstance(node, list):
            for i, cand in enumerate(node):
                if _ident(cand) == leaf:
                    del node[i]
                    removed.append(name)
                    break

    _prune_empty(data)
    save_json(target, data)
    return {"removed": removed, "kept": kept, "target": target}


def _descend(node, part):
    if isinstance(node, dict):
        return node.get(part)
    if isinstance(node, list):
        for cand in node:
            if _ident(cand) == part:
                return cand
    return None


def _prune_empty(node):
    """Drop containers we emptied, so an uninstall does not leave `"hooks": {}` behind.

    A matcher block whose last hook we just removed is also junk: it matches tool calls
    and then runs nothing. It goes too — but only when we emptied it, never when the
    user still has a hook of their own in there.
    """
    if isinstance(node, dict):
        for key in list(node.keys()):
            _prune_empty(node[key])
            if node[key] in ({}, []):
                del node[key]
    elif isinstance(node, list):
        for item in list(node):
            _prune_empty(item)
            if item in ({}, []):
                node.remove(item)
            elif isinstance(item, dict) and "matcher" in item and not item.get("hooks"):
                node.remove(item)


def unwire_hooks(target, names):
    """Remove every settings.json hook entry whose command is exactly
    ~/.claude/hooks/<name>.sh, under any event, and the blocks and events that removal
    empties. Nothing else moves — an empty container of the user's own included — and
    the file is not rewritten when nothing matched."""
    data = load_json(target)
    want = {"~/.claude/hooks/%s.sh" % n for n in names}
    removed = []
    hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(hooks, dict):
        return {"removed": removed, "target": target}
    for event in list(hooks):
        blocks = hooks[event]
        if not isinstance(blocks, list):
            continue
        kept, touched = [], False
        for block in blocks:
            inner = block.get("hooks") if isinstance(block, dict) else None
            gone = [h for h in inner or [] if isinstance(h, dict) and h.get("command") in want]
            if not gone:
                kept.append(block)
                continue
            touched = True
            removed += ["hooks/%s/%s" % (event, h["command"]) for h in gone]
            rest = [h for h in inner or [] if not (isinstance(h, dict) and h.get("command") in want)]
            if rest:
                block["hooks"] = rest
                kept.append(block)
        if touched:
            if kept:
                hooks[event] = kept
            else:
                del hooks[event]
    if removed:
        if not hooks:
            del data["hooks"]
        save_json(target, data)
    return {"removed": removed, "target": target}


def hook_wiring(snippet_path, memory_json_path, installed_hooks):
    """Build the settings.json hook block, LIMITED to hooks actually being installed.

    Wiring the full snippet would reference hooks that are not on disk. Claude Code
    then runs a missing file on every matching tool call, and the blocking hooks fail
    closed — so an over-wired settings.json does not misfire quietly, it jams.

    The snippet names Forgetful's tools by their registered prefix. Reached as a
    connector, the same tools carry the prefix memory-detect recorded, so that form is
    added beside the registered one: a matcher naming only the registered form never
    fires. memory_json_path is required, and a missing or unreadable file is an error.
    """
    with open(memory_json_path, encoding="utf-8") as fh:
        prefix = json.load(fh).get("prefix") or ""
    snippet = load_json(snippet_path)
    wanted = {"~/.claude/hooks/%s.sh" % h for h in installed_hooks}
    result = {"hooks": {}}
    for event, blocks in (snippet.get("hooks") or {}).items():
        keep_blocks = []
        for block in blocks:
            keep = [h for h in block.get("hooks", []) if h.get("command") in wanted]
            if keep:
                nb = {k: v for k, v in block.items() if k != "hooks"}
                nb["hooks"] = keep
                matcher = nb.get("matcher")
                if matcher and prefix and prefix != "mcp__forgetful__":
                    alts = matcher.split("|")
                    extra = [prefix + a[len("mcp__forgetful__"):] for a in alts
                             if a.startswith("mcp__forgetful__")]
                    nb["matcher"] = "|".join(alts + [e for e in extra if e not in alts])
                keep_blocks.append(nb)
        if keep_blocks:
            result["hooks"][event] = keep_blocks
    return result


def _hook_placements(doc):
    """hook name -> [(event, matcher alternatives, matcher as written)] in a hooks doc.

    A matcher is a `|`-separated list of tool names (templates/hooks/README.md), so it
    is compared as a SET of alternatives rather than as a string: a user who widened
    `Bash|PowerShell` to `Bash|PowerShell|Foo` still covers everything the shipped
    snippet asked for, and must not be reported as broken for doing so. A block with no
    matcher at all (SessionEnd) yields the single alternative "", which compares equal
    to another matcher-less block and to nothing else.
    """
    found = {}
    for event, blocks in (doc.get("hooks") or {}).items():
        for block in blocks or []:
            text = block.get("matcher") or ""
            alts = frozenset(a.strip() for a in text.split("|"))
            for h in block.get("hooks", []) or []:
                m = re.search(r"([A-Za-z0-9_-]+)\.sh$", h.get("command", ""))
                if m:
                    found.setdefault(m.group(1), []).append((event, alts, text))
    return found


def verify_wiring(settings_path, snippet_path, installed_hooks):
    """Re-read settings.json and report which hooks are genuinely wired.

    Installing a hook is not wiring a hook, and NAMING a hook is not wiring it either.
    Wiring is the triple (event, matcher, command). A hook listed under an event it
    never fires on, or under a matcher that does not cover the tools it exists to
    judge, is referenced by settings.json and enforces nothing — and matching the
    filename alone, which is what this function used to do, reports exactly that
    arrangement as `wired`. It is the failure shape templates/hooks/README.md calls the
    worst one a guardrail has, because it keeps reporting success. It was found by
    review: moving a hook into the `mcp__*` array left this readback printing `wired`.

    The SHIPPED SNIPPET is the expectation, so nothing here hardcodes a hook's intended
    matcher and a future hook needs no edit: every (event, matcher) the snippet wires a
    hook under must be covered in settings.json. `miswired` is a separate answer from
    `unwired` because the remedy differs — an unwired hook was never merged, a miswired
    one was merged and then moved, and re-running the installer fixes only the first.

    test-hooks.sh still proves nothing about any of this; it runs the scripts directly
    and never reads settings.json.
    """
    try:
        snippet = load_json(snippet_path)
    except json.JSONDecodeError:
        # With no expectation to judge against, no hook can be called unwired: that
        # would send the user to put an agent-scoped hook into settings.json.
        return {"wired": [], "miswired": [], "unwired": [], "agent_scoped": [],
                "error": "the shipped hook snippet is not valid JSON"}
    want = _hook_placements(snippet)
    # A hook the snippet never places is agent-scoped: its wiring lives in agent
    # frontmatter, so settings.json is not where it is expected.
    agent_scoped = sorted(n for n in installed_hooks if n not in want)
    expected = sorted(n for n in installed_hooks if n in want)
    try:
        data = load_json(settings_path)
    except json.JSONDecodeError:
        return {"wired": [], "miswired": [], "unwired": expected, "agent_scoped": agent_scoped,
                "error": "settings.json is not valid JSON"}

    have = _hook_placements(data)

    def shown(p):
        return "%s/%s" % (p[0], p[2] or "(no matcher)")

    wired, miswired, unwired = [], [], []
    for name in expected:
        actual = have.get(name, [])
        if not actual:
            unwired.append(name)
            continue
        # An expectation is met when SOME installed block fires on the same event and
        # its alternatives are a superset of the ones the snippet asked for.
        missing = [p for p in want.get(name, [])
                   if not any(a[0] == p[0] and p[1] <= a[1] for a in actual)]
        if missing:
            miswired.append({"hook": name,
                             "missing": sorted({shown(p) for p in missing}),
                             "found": sorted({shown(a) for a in actual})})
        else:
            wired.append(name)
    return {"wired": wired, "miswired": miswired, "unwired": unwired,
            "agent_scoped": agent_scoped}


# ---------------------------------------------------------------------------
# manifest
# ---------------------------------------------------------------------------

def _lost_a_recorded_fill(unit, dest, spec):
    """Did this unit's installed file lose a grant the answers file can restore?

    Unreadable either side is not a finding: a unit whose src is a directory, or
    whose dest is not text, has no `tools:` line to lose anything from.
    """
    values = (spec or {}).get("values") or {}
    if not values:
        return False
    try:
        tpl_line = _tools_line(read(unit["src"]))
        got_line = _tools_line(read(dest))
    except (OSError, UnicodeDecodeError):
        return False
    if tpl_line is None or got_line is None:
        return False
    return bool(lost_fills(tpl_line, got_line, values))


def _unit_bytes(path):
    """Return {rel: bytes} map of files under path."""
    if os.path.isdir(path):
        files = {}
        for rel in _walk_rel(path):
            full = os.path.join(path, rel)
            with open(full, "rb") as f:
                files[rel.replace(os.sep, "/")] = f.read()
        return files
    with open(path, "rb") as f:
        return {"": f.read()}


def _lf_digest(files, is_dir):
    """Return hex sha256 digest of files normalized to LF."""
    if not is_dir:
        content = next(iter(files.values())) if files else b""
        normalised = content.replace(b"\r\n", b"\n")
        return hashlib.sha256(normalised).hexdigest()
    h = hashlib.sha256()
    for rel in sorted(files):
        normalised = files[rel].replace(b"\r\n", b"\n")
        h.update(rel.encode("utf-8"))
        h.update(hashlib.sha256(normalised).hexdigest().encode("utf-8"))
    return h.hexdigest()


def _git(cwd, *args):
    """Return stdout bytes from git command, or None on failure."""
    try:
        res = subprocess.run(["git", "-C", cwd, *args], capture_output=True, timeout=15)
        if res.returncode != 0:
            return None
        return res.stdout
    except (OSError, subprocess.SubprocessError):
        return None


def _shipped_versions(src):
    """Yield {rel: bytes} map for each committed revision of src, newest first."""
    d = os.path.dirname(src)
    base = os.path.basename(src)
    prefix_bytes = _git(d, "rev-parse", "--show-prefix")
    if prefix_bytes is None:
        return
    prefix = prefix_bytes.decode("utf-8").strip()
    path = prefix + base
    revs_bytes = _git(d, "rev-list", "HEAD", "--", base)
    if revs_bytes is None:
        return
    revs = [r.strip() for r in revs_bytes.decode("utf-8").splitlines() if r.strip()]
    if not os.path.isdir(src):
        for rev in revs:
            blob = _git(d, "cat-file", "blob", rev + ":" + path)
            if blob is None:
                continue
            yield {"": blob}
    else:
        memo = {}
        for rev in revs:
            listing = _git(d, "ls-tree", "--full-tree", "-r", "-z", rev + ":" + path)
            if listing is None:
                continue
            entries = [e for e in listing.split(b"\0") if e]
            files_map = {}
            skip_rev = False
            for entry in entries:
                parts = entry.split(b"\t", 1)
                if len(parts) != 2:
                    continue
                meta, rel_b = parts
                meta_parts = meta.split(b" ")
                if len(meta_parts) < 3:
                    continue
                _, type_, sha_b = meta_parts[0], meta_parts[1], meta_parts[2]
                if type_ != b"blob":
                    continue
                rel = rel_b.decode("utf-8")
                sha = sha_b.decode("ascii")
                if sha not in memo:
                    blob = _git(d, "cat-file", "blob", sha)
                    if blob is None:
                        skip_rev = True
                        break
                    memo[sha] = blob
                files_map[rel] = memo[sha]
            if skip_rev:
                continue
            yield files_map


def _as_installed(files, unit, config):
    """`files` ({rel: bytes}) as the install path would have written them for `unit`
    under the answers recorded in `config`, or None when those answers change nothing."""
    config = config or {}
    src = unit["src"]
    prefix = config.get("serena_prefix") or ""
    ph = config.get("placeholders") or {}
    values = ph.get("values") or {}
    delete = ph.get("delete") or []
    tracker = (config.get("tracker") or {}).get("values") or {}
    if unit.get("kind") != "tracker":
        tracker = {}
    memory = config.get("memory") or {}
    swap = memory.get("server") == "forgetful" and "forgetful.SKILL.md" in files
    wiring = config.get("serena_wiring") if config.get("serena_route") == "C" else None
    if not (prefix or values or delete or tracker or swap or wiring):
        return None
    out = {}
    for rel, data in files.items():
        try:
            text = data.replace(b"\r\n", b"\n").decode("utf-8")
        except UnicodeDecodeError:
            out[rel] = data
            continue
        # Same order as install_stage_body: the Serena rewrite, the route C wiring from
        # the RECORDED snapshot (never the live map), then the placeholder fill.
        is_md = (rel or os.path.basename(src)).endswith(".md")
        if prefix:
            text = text.replace("mcp__serena__", prefix)
        if wiring and is_md:
            text = _wire_text(text, wiring)
        if is_md:
            text = _fill_text(text, values, delete)
        if tracker and rel == "":
            for token, value in tracker.items():
                if os.name == "nt":
                    # Older records hold /c/... as typed, while msys had tracker_apply
                    # write C:/... into the file.
                    value = re.sub(r"^/([A-Za-z])(?=/)",
                                   lambda m: m.group(1).upper() + ":", value)
                text = text.replace(token, value)
        out[rel] = text.encode("utf-8")
    if swap:
        # Mirrors memory_schema_swap in install.sh.
        skill = out.pop("forgetful.SKILL.md")
        mem_prefix = memory.get("prefix") or ""
        if mem_prefix and mem_prefix != "mcp__forgetful__":
            try:
                skill = skill.decode("utf-8").replace("mcp__forgetful__", mem_prefix).encode("utf-8")
            except UnicodeDecodeError:
                pass
        out["SKILL.md"] = skill
    return out


def _matches_a_shipped_version(unit, dest, config=None):
    """An installed unit equal, modulo CRLF, to a committed version of its template
    is stale, not edited. Each candidate is compared raw first, then as the answers
    recorded in `config` would have rewritten and filled it. The current template is
    tried both ways before the history, so an up-to-date filled file spawns no git."""
    src = unit["src"]
    is_dir = os.path.isdir(src)
    try:
        got = _lf_digest(_unit_bytes(dest), is_dir)
        tpl_files = _unit_bytes(src)
    except OSError:
        return None
    if _lf_digest(tpl_files, is_dir) == got:
        return "template"
    filled = _as_installed(tpl_files, unit, config)
    if filled is not None and _lf_digest(filled, is_dir) == got:
        return "template"
    seen = []
    for files in _shipped_versions(src):
        if _lf_digest(files, is_dir) == got:
            return "older"
        seen.append(files)
    if filled is None:
        return None
    for files in seen:
        older = _as_installed(files, unit, config)
        if older is not None and _lf_digest(older, is_dir) == got:
            return "older"
    return None


def _serena_route_moved(config, serena):
    """Does this run answer the Serena question differently from the recorded run?

    `serena` is this run's (prefix, route). None, or a config with no recorded
    prefix, is never a move: there is nothing to compare against.
    """
    config = config or {}
    if serena is None or "serena_prefix" not in config:
        return False
    was_c = config.get("serena_route") == "C" and bool(config.get("serena_wiring"))
    was = (config.get("serena_prefix") or "", "C" if was_c else "")
    now = (serena[0] or "", "C" if serena[1] == "C" else "")
    return was != now


def _names_serena(unit):
    """Does the unit's template name a Serena tool by the template's own prefix?"""
    try:
        return any(b"mcp__serena__" in data for data in _unit_bytes(unit["src"]).values())
    except OSError:
        return False


def exclusive_siblings(units, uid, recorded):
    """The recorded uids that share `uid`'s `exclusive` tag: one destination, at most one ours.

    A record this clone no longer ships has no unit and so no tag; it counts as a
    sibling when it recorded the same destination.
    """
    unit = units.get(uid) or {}
    tag = unit.get("exclusive")
    if not tag:
        return []
    dest = os.path.normcase(os.path.normpath(unit.get("dest") or ""))

    def sibling(r):
        if r in units:
            return units[r].get("exclusive") == tag
        rdest = (recorded.get(r) or {}).get("dest")
        return bool(rdest) and os.path.normcase(os.path.normpath(rdest)) == dest

    return sorted(r for r in recorded if r != uid and sibling(r))


def _matches_retired_template(src, dest):
    """`dest` equals, modulo CRLF, a committed version of the retired template `src`,
    which is no longer on disk — only its history is."""
    try:
        got = _lf_digest(_unit_bytes(dest), False)
    except OSError:
        return False
    return any(_lf_digest(files, False) == got for files in _shipped_versions(src))


def _retired_hook_row(uid, rec, dest, src_dir):
    """The plan row for a retired hook that is recorded, or on disk at `dest`.

      * retire       — unwire it and delete the file: already gone, still the bytes we
                       recorded, or a committed version of its template
      * retire-kept  — unwire it and keep the file: adopted, changed since, or unknown
    """
    current = hash_path(dest)
    adopted = bool(rec and rec.get("adopted"))
    if current is None:
        action = "retire"
    elif adopted:
        action = "retire-kept"
    elif rec and current == rec.get("hash"):
        action = "retire"
    elif src_dir and _matches_retired_template(
            os.path.join(src_dir, uid.split(":", 1)[1] + ".sh"), dest):
        action = "retire"
    else:
        action = "retire-kept"
    return (action, uid, (rec or {}).get("kind", "hook"), "-", dest)


def drop_retired_paths(added, snippet_path):
    """`added` without the settings.json paths a retired hook left behind: any path that
    names a retired hook's command, and any under an event the hook snippet no longer
    wires. Whatever is still under them is the user's, and remove must not take it."""
    events = set((load_json(snippet_path).get("hooks") or {}).keys())
    commands = ["/hooks/%s.sh" % name for name in RETIRED_HOOKS]

    def stale(path):
        if any(c in json.dumps(path) for c in commands):
            return True
        return len(path) >= 2 and path[0] == "hooks" and path[1] not in events

    return [p for p in added if not stale(p)]


# Units the user is MEANT to change after install. The installer ships them empty or as
# a stub and tells the user to fill them in: the allowlist gets the repos Claude may push
# to, the global CLAUDE.md gets the user's own rules, tracker.md gets its answers, a view
# is filled by a skill, and the two stub skills get the user's schema and guidelines.
# An edit to one of these is the setup working, not drift, so `update` never replaces
# it with this version — doing so would undo that setup on every run (an emptied
# allowlist blocks every push). Every other edited file is replaced, with a .bak.
FILLED_IN_KINDS = ("allowlist", "claude-md", "tracker", "view")
FILLED_IN_UNITS = ("skill:memory-schema", "skill:review-guidelines")


def _filled_in_by_user(uid, unit):
    """True for a unit the user is meant to fill in, which an update leaves alone."""
    return uid in FILLED_IN_UNITS or unit.get("kind") in FILLED_IN_KINDS


def _unchanged_since_install(rec, dest):
    """`dest` still holds the bytes recorded in `rec`, line endings aside. Needs no git
    history, so it also holds for a filled-in file and in a shallow clone."""
    recorded = rec.get("hash")
    try:
        if hash_path(dest) == recorded:
            return True
        with open(dest, "rb") as fh:
            lf = fh.read().replace(b"\r\n", b"\n")
    except OSError:
        return False
    return recorded in (hashlib.sha256(lf).hexdigest(),
                        hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest())


def _written_hash(rec):
    """The recorded hash, when it is of bytes this installer wrote or checked; else None.
    Adoption records the user's own bytes, so an adopted record has no trusted hash, and
    its content is compared, until a later run has written the file or found it equal to
    the template and marked it "wrote"."""
    if rec.get("adopted") and not rec.get("wrote"):
        return None
    return rec.get("hash")


def plan_install(units, manifest, selected, spec=None, serena=None, replace_edited=False):
    """Decide, per selected unit, what an install run may actually do to it.

    Twelve actions. Four of them write a file and one deletes one:
      * install        — nothing there yet
      * upgrade        — there, and still byte-identical to what we last wrote,
                         or equal to a version this clone shipped, or written by a
                         recorded sibling of an exclusive group being switched away from
      * current        — there, ours, and already the version we ship
      * replace-edited — there, changed since we wrote it, and matches nothing this
                         clone ever shipped, on an UPDATE (`replace_edited`). Replaced
                         with this version; install.sh keeps the old copy as a .bak
                         first. Reported.
      * skip-edited    — the same on an install re-run, or for a file the user is
                         MEANT to fill in (see _filled_in_by_user), or one written by
                         an exclusive sibling. Left alone. Reported.
      * replace-adopted — adopted, not yet written by us, and an older version of ours,
                         or (on an update) no version of ours and not a file the user
                         fills in. Replaced, with the same .bak as replace-edited.
                         Also an older version adopted under an exclusive sibling that
                         this run switches away from.
      * skip-adopted   — adopted, not yet written by us, matching no version, and not
                         replaced. Left alone. Reported.
      * skip-foreign   — there, and no record of us putting it there. Left alone.
      * orphan         — recorded, this clone no longer ships it, and still on disk.
                         Reported only.
      * untrack        — recorded, no longer shipped, and gone from disk. Its record
                         is dropped.
      * retire         — a RETIRED_HOOKS hook, recorded or on disk: unwired, its file
                         deleted, its record dropped. See _retired_hook_row. Also a
                         recorded RETIRED_UNITS unit the user neither changed nor
                         adopted, on an UPDATE (`replace_edited`): file and record go.
      * retire-kept    — a retired hook, but the file is the user's and stays.

    'replace-edited' keeps an update from freezing a file forever: a file that matches
    no version this clone shipped is never brought up to date otherwise. It is never a
    silent clobber — the old copy is kept beside it and named in the summary. A file
    the user is meant to fill in is the exception: replacing it would undo the setup
    the installer itself asked for, on every update. Only `update` replaces: an install
    re-run (a Serena route switch, a tracker switch) shows the user a confirm screen
    about a different change and keeps their edit, as it always has.

    An adopted record's hash is of the user's bytes, not of anything we wrote, so it is
    not trusted until the record carries "wrote" (see _written_hash). Until then the file
    is compared with the shipped versions on every run.

    `replace_edited` is True on `update` only. Every caller in install.sh passes the
    run's mode, so the confirm preview and the run plan from the same arguments.

    `spec` is the recorded placeholder answers, and it is what turns `current` into
    `upgrade` for a file that lost a grant. Optional because a fresh install has no
    answers on record yet, and every unit is `install` there anyway.

    `serena` is this run's Serena (prefix, route). When it differs from the recorded
    one, a `current` unit whose template names a Serena tool is `upgrade`: the file
    holds the recorded route's tool names, and on route C its per-repo servers, which
    the prefix rewrite and the route C wiring never match. An edited file stays
    `replace-edited` or `skip-edited`.
    """
    recorded = manifest.get("units") or {}
    config = manifest.get("config")
    serena_moved = _serena_route_moved(config, serena)
    hook_src = hook_dest = None
    for u in units.values():
        if u["kind"] == "hook":
            hook_src, hook_dest = os.path.dirname(u["src"]), os.path.dirname(u["dest"])
            break
    retired = {"hook:" + name for name in RETIRED_HOOKS}
    rows = []
    for uid in selected:
        unit = units.get(uid)
        rec = recorded.get(uid)
        if not unit and uid in retired and rec is not None and rec.get("dest"):
            rows.append(_retired_hook_row(uid, rec, rec["dest"], hook_src))
            continue
        if not unit:
            if rec is not None:
                # "-" and not "": install.sh reads these rows with `read -r` under
                # IFS=$'\t', and TAB is IFS WHITESPACE, so a run of tabs collapses
                # into ONE delimiter. An empty src column therefore does not arrive
                # as an empty field — it vanishes, and every column after it shifts
                # left, which silently emptied the destination path this row exists
                # to report. Never emit an empty column into a TSV read this way.
                gone = not rec.get("dest") or hash_path(rec["dest"]) is None
                if gone:
                    action = "untrack"
                elif (replace_edited and uid in RETIRED_UNITS and not rec.get("adopted")
                        and _unchanged_since_install(rec, rec["dest"])):
                    action = "retire"
                else:
                    action = "orphan"
                rows.append((action, uid, rec.get("kind", "?"), "-", rec.get("dest", "")))
            continue
        dest = unit["dest"]
        current = hash_path(dest)
        if current is None:
            action = "install"
        elif rec is None:
            sib = exclusive_siblings(units, uid, recorded)
            if sib:
                # No record for this uid, but a recorded sibling wrote this file, so
                # it is ours: judged by the sibling's record, never offered for adoption.
                srec = recorded[sib[0]]
                shipped = None
                if current != _written_hash(srec) and sib[0] in units:
                    shipped = _matches_a_shipped_version(units[sib[0]], dest, config)
                if shipped == "older" and _written_hash(srec) is None:
                    # Adopted and never written since, as below: keep a copy.
                    action = "replace-adopted"
                elif shipped or current == _written_hash(srec):
                    action = "upgrade"
                else:
                    action = "skip-edited"
            else:
                # On disk but not ours — a hand-copied file from the manual path.
                # Never adopted HERE: install.sh offers adoption on the confirm stage and
                # records it as "adopted": True in the manifest, which permanently exempts
                # the unit from removal. Adopting silently would instead let a later remove
                # delete work this script never wrote.
                action = "skip-foreign"
        elif current != _written_hash(rec):
            shipped = _matches_a_shipped_version(unit, dest, config)
            # Adopted and never written since: the bytes are the user's, so replacing
            # them keeps a copy even when they are an older version of ours.
            theirs = _written_hash(rec) is None
            if shipped == "template":
                # A hook that differs from the template only by CRLF is rewritten:
                # its shebang line does not run on Linux or macOS. So is the library
                # every hook sources: CRLF there breaks all of them at once.
                if unit["kind"] in ("hook", "hook-lib") and current != unit["source_hash"]:
                    action = "upgrade"
                else:
                    action = "current"
            elif shipped == "older":
                action = "replace-adopted" if theirs else "upgrade"
            elif replace_edited and not _filled_in_by_user(uid, unit):
                action = "replace-adopted" if theirs else "replace-edited"
            else:
                action = "skip-adopted" if theirs else "skip-edited"
        elif rec.get("source_hash") == unit["source_hash"]:
            action = "current"
            # ...unless the file lost a grant we have an answer for. The template
            # has not moved, so nothing here is out of date — but the pre-#105
            # installer could DELETE a token from the installed file, and once the
            # literal token is gone apply_placeholders has nothing left to match,
            # so a `current` unit is never copied and never filled again. Rewriting
            # it from the template is the only thing that puts the token back where
            # the existing fill can reach it.
            #
            # ANSWER SOURCE: spec["values"] — $PH_SPEC, the same recorded answers
            # every other unit is filled from, and populated before planning on both
            # the install and the update path. VALUES ONLY, never `delete`: a
            # recorded delete is a decision somebody made, and triggering on one
            # would mean rewriting a file in order to re-apply a deletion. Reading
            # only values means this can put a grant back and can never take one
            # away.
            if _lost_a_recorded_fill(unit, dest, spec):
                action = "upgrade"
        else:
            action = "upgrade"
        if action == "current" and serena_moved and _names_serena(unit):
            action = "upgrade"
        rows.append((action, uid, unit["kind"], unit["src"], dest))
    # An exclusive unit that writes its destination replaces the unshipped record
    # there, so that record is not reported as still installed.
    claimed = {os.path.normcase(os.path.normpath(r[4])) for r in rows
               if r[0] in ("install", "upgrade", "replace-adopted")
               and (units.get(r[1]) or {}).get("exclusive")}
    rows = [r for r in rows
            if not (r[0] == "orphan" and os.path.normcase(os.path.normpath(r[4])) in claimed)]
    # A retired hook not planned above: recorded but not selected, or a hand copy.
    for uid in sorted(retired - {r[1] for r in rows}):
        rec = recorded.get(uid)
        dest = (rec or {}).get("dest") or (
            os.path.join(hook_dest, uid.split(":", 1)[1] + ".sh") if hook_dest else None)
        if dest and hash_path(dest) is not None:
            rows.append(_retired_hook_row(uid, rec, dest, hook_src))
    return rows


def plan_state(manifest, units, spec=None):
    """The `list` view: what an update would do, without doing it.

    Adds two things plan_remove does not report: whether a unit is OUTDATED (the
    template moved since we installed it), and which units this clone ships that
    are not installed at all.

    `spec` is the recorded placeholder answers, and it plays the same part here
    that it plays in plan_install: a unit that lost a fill is something an update
    would change, so it is not `current`. Optional, because a machine with no
    recorded answers has nothing to have lost.
    """
    rows = []
    recorded = manifest.get("units") or {}
    for uid, rec in sorted(recorded.items()):
        dest = rec.get("dest")
        current = hash_path(dest) if dest else None
        unit = units.get(uid)
        # A unit no longer shipped has nothing to compare an adopted file with, so its
        # recorded hash is all there is, and an untouched one still reads `orphaned`.
        expected = _written_hash(rec) if unit is not None else rec.get("hash")
        if current is None:
            state = "missing"
        elif current != expected:
            if unit is None:
                state = "edited"
            else:
                shipped = _matches_a_shipped_version(unit, dest, manifest.get("config"))
                if shipped == "template":
                    if unit["kind"] in ("hook", "hook-lib") and current != unit["source_hash"]:
                        state = "outdated"
                    else:
                        state = "current"
                elif shipped == "older":
                    state = "outdated"
                else:
                    state = "edited"
        elif unit is None:
            # Recorded, still on disk, byte-identical to what we wrote — and this
            # clone no longer ships a template for it. A rename or a removal. The
            # `unit and ...` guard below short-circuits falsy here, so the else
            # used to call it "current", i.e. "the same version this clone ships",
            # about a unit this clone does not ship at all.
            #
            # After missing/edited on purpose: a file that is gone, or that the
            # user has since changed, is better described by those.
            state = "orphaned"
        elif unit["source_hash"] != rec.get("source_hash"):
            state = "outdated"
        else:
            state = "current"
            # ...unless the file lost a grant we have an answer for. Same
            # condition and the SAME detector as plan_install's `current` ->
            # `upgrade`: one definition of "lost a fill", so the listing and the
            # run it describes cannot drift apart. `outdated` because that is
            # already the state meaning "an update would change this" — which is
            # the question `list` is asked — and because it is the only state
            # n_out counts. Calling it `current` kept the unit out of the "N would
            # be brought up to date" total, and then `update` rewrote it anyway.
            if _lost_a_recorded_fill(unit, dest, spec):
                state = "outdated"
        rows.append((state, uid, rec.get("kind", "?")))
    for uid in sorted(units):
        if uid not in recorded and not exclusive_siblings(units, uid, recorded):
            rows.append(("available", uid, units[uid]["kind"]))
    return rows


def adopt_state(units, manifest, foreign, spec, serena, memory, wiring):
    """(uid, dest, state) for each (uid, dest) in `foreign`, the files adoption would record.

    state: same (the current template, raw or as this run fills it), older (a committed
    version), yours (matches nothing and is filled in by the user), differs (matches
    nothing). The answers are this run's, not the ones on record: the screen is shown
    before anything is recorded."""
    spec = spec or {}
    config = dict(manifest.get("config") or {})
    config["placeholders"] = {"values": spec.get("values") or {},
                              "delete": spec.get("delete") or []}
    config["serena_prefix"], config["serena_route"] = serena
    config["serena_wiring"] = wiring
    config["memory"] = memory
    rows = []
    for uid, dest in foreign:
        shipped = _matches_a_shipped_version(units[uid], dest, config)
        if shipped == "template":
            state = "same"
        elif shipped == "older":
            state = "older"
        elif _filled_in_by_user(uid, units[uid]):
            state = "yours"
        else:
            state = "differs"
        rows.append((uid, dest, state))
    return rows


def plan_remove(manifest, units=None):
    """Decide, per recorded unit, what a remove run may actually delete.

    Only a file still matching the hash we recorded, or equal to a version this clone
    ships, is ours to delete; anything else is gone already or has the user's changes
    in it, and stays. `units` is the current discovery; without it only the recorded
    hash counts, which keeps every changed file.

    'keep-adopted' is the fourth answer, and it does not consult the hash at all. An
    adopted unit was on disk BEFORE this script ever ran — the user consented to it
    being managed, which buys updates, not the right to delete it. Matching hashes
    only prove we last wrote what is there now, never that we put it there first.
    """
    units = units or {}
    rows = []
    for uid, rec in sorted((manifest.get("units") or {}).items()):
        dest = rec.get("dest")
        current = hash_path(dest) if dest else None
        if current is None:
            action = "gone"
        elif rec.get("adopted"):
            action = "keep-adopted"
        elif current == rec.get("hash"):
            action = "remove"
        elif uid in units and _matches_a_shipped_version(units[uid], dest,
                                                         manifest.get("config")):
            action = "remove"
        else:
            action = "keep-edited"
        rows.append((action, uid, rec.get("kind", "?"), dest or ""))
    return rows


def tsv(rows):
    for row in rows:
        sys.stdout.write("\t".join(str(c) for c in row) + "\n")


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------

def main(argv):
    if len(argv) < 2:
        raise SystemExit("usage: install-lib.py <subcommand> [args]")
    cmd = argv[1]
    a = argv[2:]

    if cmd == "discover":
        out(discover(a[0], a[1]))
    elif cmd == "resolve-deps":
        units = json.loads(read(a[0]))
        full, pulled = resolve_deps(units, json.loads(a[1]))
        out({"selected": full, "pulled_in": pulled})
    elif cmd == "hash":
        out({"path": a[0], "hash": hash_path(a[0])})
    elif cmd == "scan-placeholders":
        out(scan_placeholders(a))
    elif cmd == "apply-placeholders":
        spec = json.loads(read(a[0]))
        out({"changed": apply_placeholders(spec["paths"], spec["values"], spec["delete"])})
    elif cmd == "serena-detect":
        # Optional 3rd arg: the claude home, where route C's repo map lives.
        out(serena_detect(a[0], a[1], a[2] if len(a) > 2 else None))
    elif cmd == "serena-discover":
        out(serena_discover(a[0], a[1], a[2], a[3] if len(a) > 3 else None))
    elif cmd == "memory-detect":
        out(memory_detect(a[0], a[1]))
    elif cmd == "tracker-detect":
        out(tracker_detect(a[0], a[1]))
    elif cmd == "tracker-route":
        out(tracker_route(a[0] if a else ""))
    elif cmd == "audit-grants":
        # Optional 4th/5th args: the chosen adapter and the registered tracker MCP,
        # which together say whether a deleted tracker token was the right answer.
        out(audit_grants(a[0], a[1], a[2], *a[3:5]))
    elif cmd == "contract-check":
        out(contract_check(a[0]))
    elif cmd == "contract-version":
        out(PLACEHOLDER_CONTRACT)
    elif cmd == "serena-rewrite":
        out({"changed": rewrite_serena(json.loads(read(a[0])), a[1])})
    elif cmd == "serena-wire":
        # paths.json, then a repo map plus profiles.json, or a recorded wiring alone.
        wiring = serena_wiring(a[1], a[2]) if len(a) > 2 else json.loads(read(a[1]))
        out({"changed": wire_route_c(json.loads(read(a[0])), wiring), "wiring": wiring})
    elif cmd == "merge-json":
        out(merge_json(a[0], json.loads(read(a[1]))))
    elif cmd == "unmerge-json":
        out(unmerge_json(a[0], json.loads(read(a[1]))))
    elif cmd == "hook-wiring":
        out(hook_wiring(a[0], a[1], a[2:]))
    elif cmd == "unwire-hooks":
        out(unwire_hooks(a[0], a[1:]))
    elif cmd == "verify-wiring":
        out(verify_wiring(a[0], a[1], a[2:]))
    elif cmd == "plan-install":
        units = json.loads(read(a[0]))
        manifest = load_json(a[1])
        selected = [l.strip() for l in read(a[2]).splitlines() if l.strip()]
        # Optional 4th arg: the recorded placeholder answers, which are what let
        # a `current` unit be reclassified when it lost a fill. Absent on a fresh
        # install — load_json returns {} for a path that is not there — and every
        # unit is `install` in that run, so the check has nothing to do anyway.
        spec = load_json(a[3]) if len(a) > 3 else None
        # Optional 5th and 6th: this run's Serena prefix and route, either may be "".
        serena = (a[4], a[5]) if len(a) > 5 else None
        # Optional 7th: the run's mode. Only `update` replaces an edited file.
        replace = len(a) > 6 and a[6] == "update"
        tsv(plan_install(units, manifest, selected, spec, serena, replace))
    elif cmd == "plan-state":
        # Optional 3rd arg: the recorded placeholder answers, for the same reason
        # plan-install takes an optional 4th — a unit that lost a fill is not
        # `current`. Absent, or a path that is not there, means load_json reads {}
        # and the check has nothing to find.
        spec = load_json(a[2]) if len(a) > 2 else None
        tsv(plan_state(load_json(a[0]), json.loads(read(a[1])), spec))
    elif cmd == "adopt-state":
        # units, manifest, foreign.txt (uid TAB dest), placeholder spec, prefix, route,
        # memory.json, then route C's wiring from the sources serena_wire_run takes: the
        # recorded snapshot, else the repo map and profiles.json. Writes no file.
        wiring = None
        if a[5] == "C":
            wiring = load_json(a[7]) if os.path.exists(a[7]) else serena_wiring(a[8], a[9])
        foreign = [line.split("\t", 1) for line in read(a[2]).splitlines() if line]
        tsv(adopt_state(json.loads(read(a[0])), load_json(a[1]), foreign,
                        load_json(a[3]), (a[4], a[5]), load_json(a[6]), wiring))
    elif cmd == "plan-remove":
        units = json.loads(read(a[1])) if len(a) > 1 else None
        tsv(plan_remove(load_json(a[0]), units))
    elif cmd == "units-tsv":
        units = json.loads(read(a[0]))
        tsv(sorted(
            (u["kind"], u["id"].split(":", 1)[1], u["id"], len(u["needs"]))
            for u in units.values()))
    elif cmd == "json-get":
        out(load_json(a[0]))
    elif cmd == "json-put":
        save_json(a[0], json.loads(read(a[1])))
        out({"written": a[0]})
    else:
        raise SystemExit("unknown subcommand: %s" % cmd)


if __name__ == "__main__":
    main(sys.argv)
