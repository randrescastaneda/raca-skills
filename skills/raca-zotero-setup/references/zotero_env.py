#!/usr/bin/env python3
"""Look at, switch and restore the Zotero connection of Codex and Claude Code.

  zotero_env.py status [--json]             look only; changes nothing
  zotero_env.py tools [--json] -- CMD ...   list the tools of a local MCP server
  zotero_env.py switch MODE [options]       pyzotero, hybrid or official
  zotero_env.py rollback [--to FOLDER]      put the previous connection back
  zotero_env.py call CLIENT SERVER JOB [ARGS]   one call through a registered connection;
                                            ARGS is JSON, or - to read it from standard input
  zotero_env.py group                       list my group libraries
  zotero_env.py group NAME JOB [ARGS]       one reading call in a group library; it cannot change it
  zotero_env.py group-change NAME JOB ARGS  one change in a group library; shows the old values too
  zotero_env.py group-change personal untag ARGS   takes tags off a record of my personal library

Needs Python 3.11 or newer and nothing else. It talks only to this computer.
It never opens the stored Zotero key, and never prints other settings.
"""

import argparse
import concurrent.futures
import datetime as dt
import html
import json
import os
from pathlib import Path
import platform
import queue
import re
import shutil
import subprocess
import sys
import threading
import tomllib
import unicodedata
import urllib.error
import urllib.request

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parents[1]
PROVIDERS = json.loads((HERE / "providers.json").read_text(encoding="utf-8"))
RACA = ("raca-zotero-setup", "raca-zotero", "raca-literature-review",
        "raca-citation-audit", "raca-research-writing")
PY = "pyzotero"
RISKY = re.compile(r"delete|merge|trash", re.I)
HOST = "http://127.0.0.1:23119"


class Problem(Exception):
    """A failure to report in plain words."""


# ---- where things are ----

def home():
    return Path.home()


def codex_file():
    return Path(os.environ.get("CODEX_HOME") or home() / ".codex") / "config.toml"


def claude_files():
    folder = os.environ.get("CLAUDE_CONFIG_DIR")
    if folder:
        return Path(folder) / ".claude.json", Path(folder) / "settings.json"
    return home() / ".claude.json", home() / ".claude" / "settings.json"


def state_dir():
    return Path(os.environ.get("XDG_CONFIG_HOME") or home() / ".config") / "raca-zotero"


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def write_private(path, text):
    """Replace a file in one step and keep its permissions."""
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o600
    temp = path.with_name(path.name + ".raca-new")
    temp.write_text(text, encoding="utf-8")
    temp.chmod(mode)
    os.replace(temp, path)


# ---- the two clients ----

def toml_value(value):
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{json.dumps(k)} = {toml_value(v)}" for k, v in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(map(toml_value, value)) + "]"
    if isinstance(value, (bool, int, float, str)):
        return json.dumps(value, ensure_ascii=False)
    raise Problem(f"cannot rewrite a Codex setting of type {type(value).__name__}")


class Codex:
    name = "codex"

    def settings(self):
        path = codex_file()
        return tomllib.loads(path.read_text(encoding="utf-8") if path.exists() else "")

    def servers(self):
        return self.settings().get("mcp_servers", {})

    def view(self, server):
        """The connection as a common shape: command, args, blocked tools, active."""
        entry = self.servers().get(server)
        if entry is None:
            return None
        return {"command": entry.get("command"), "args": entry.get("args", []),
                "deny": sorted(entry.get("disabled_tools", [])),
                "active": entry.get("enabled", True)}

    def save(self, server):
        return self.servers().get(server)

    def restore(self, server, entry):
        path = codex_file()
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        want = tomllib.loads(text)
        kept, skipping = [], False
        header = re.compile(r"^\s*\[\[?\s*mcp_servers\s*\.\s*[\"']?" + re.escape(server) + r"[\"']?\s*(\.|\])")
        for line in text.splitlines():
            if line.lstrip().startswith("["):
                skipping = bool(header.match(line))
            if not skipping:
                kept.append(line)
        new = "\n".join(kept).rstrip("\n") + "\n" if kept else ""
        want.get("mcp_servers", {}).pop(server, None)
        if entry is not None:
            new += f"\n[mcp_servers.{toml_key(server)}]\n"
            new += "".join(f"{toml_key(k)} = {toml_value(v)}\n" for k, v in entry.items())
            want.setdefault("mcp_servers", {})[server] = entry
        got = tomllib.loads(new)
        for side in (want, got):
            if not side.get("mcp_servers", True):
                side.pop("mcp_servers")
        if got != want:
            raise Problem("the Codex settings file has a layout this script cannot edit safely")
        write_private(path, new)

    def apply(self, server, view):
        entry = dict(self.servers().get(server, {}))
        entry["command"], entry["args"] = view["command"], view["args"]
        entry.pop("disabled_tools", None)
        entry.pop("enabled", None)
        if view["deny"]:
            entry["disabled_tools"] = view["deny"]
        if not view["active"]:
            entry["enabled"] = False
        self.restore(server, entry)


def toml_key(key):
    return key if re.fullmatch(r"[A-Za-z0-9_-]+", key) else json.dumps(key)


class Claude:
    name = "claude"

    def entry(self, server):
        return read_json(claude_files()[0]).get("mcpServers", {}).get(server)

    def rules(self, server):
        deny = read_json(claude_files()[1]).get("permissions", {}).get("deny", [])
        return [r for r in deny if r == f"mcp__{server}" or r.startswith(f"mcp__{server}__")]

    def view(self, server):
        entry = self.entry(server)
        if entry is None:
            return None
        rules = self.rules(server)
        return {"command": entry.get("command"), "args": entry.get("args", []),
                "deny": sorted(r.split("__", 2)[2] for r in rules if r.count("__") > 1),
                "active": f"mcp__{server}" not in rules}

    def save(self, server):
        return {"entry": self.entry(server), "rules": self.rules(server)}

    def restore(self, server, saved):
        saved = saved or {"entry": None, "rules": []}
        if self.entry(server) != saved["entry"]:
            # Claude Code rewrites this file while it runs, so let it make the edit.
            if self.entry(server) is not None:
                self.cli("remove", "--scope", "user", server)
            if saved["entry"] is not None:
                self.cli("add-json", "--scope", "user", server, json.dumps(saved["entry"]))
        if self.rules(server) != saved["rules"]:
            path = claude_files()[1]
            data, old = read_json(path), self.rules(server)
            permissions = data.setdefault("permissions", {})
            deny = [r for r in permissions.get("deny", []) if r not in old] + saved["rules"]
            permissions["deny"] = deny
            if not deny:
                del permissions["deny"]
            if not permissions:
                del data["permissions"]
            write_private(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")

    def apply(self, server, view):
        entry = dict(self.entry(server) or {"type": "stdio", "env": {}})
        entry["command"], entry["args"] = view["command"], view["args"]
        rules = [f"mcp__{server}__{tool}" for tool in view["deny"]]
        if not view["active"]:
            rules.append(f"mcp__{server}")
        self.restore(server, {"entry": entry, "rules": rules})

    @staticmethod
    def cli(*args):
        exe = shutil.which("claude")
        if not exe:
            raise Problem("the claude command is missing, so its connection cannot be changed")
        done = subprocess.run([exe, "mcp", *args], capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise Problem(f"claude mcp {args[0]} failed: {(done.stderr or done.stdout).strip()[:200]}")


CLIENTS = (Codex(), Claude())


# ---- talking to a local MCP server ----

def list_tools(command, timeout=40, call=None):
    """Start a server, ask for its tools and stop it. Returns the raw tool list.

    With call=(tool, arguments), make that one call and return its text instead.
    """
    try:
        proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    except OSError as error:
        raise Problem(f"cannot start {command[0]}: {error.strerror}") from None
    lines = queue.Queue()

    def reader():
        for line in proc.stdout:
            lines.put(line)
        lines.put(None)

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()

    def ask(number, method, params):
        send({"jsonrpc": "2.0", "id": number, "method": method, "params": params})
        while True:
            line = lines.get(timeout=timeout)
            if line is None:
                raise Problem(f"{command[0]} stopped before answering")
            try:
                reply = json.loads(line)
            except ValueError:
                continue
            if reply.get("id") == number:
                if "error" in reply and method == "tools/call":  # an answer too: the change may have been made
                    return {"content": [{"text": str(reply["error"])}], "isError": True}
                if "error" in reply:
                    raise Problem(f"{command[0]} answered with an error to {method}")
                return reply["result"]

    def send(message):
        proc.stdin.write(json.dumps(message) + "\n")
        proc.stdin.flush()

    try:
        ask(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                              "clientInfo": {"name": "raca-zotero-setup", "version": "1"}})
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        if call:
            answer = ask(2, "tools/call", {"name": call[0], "arguments": call[1]})
            text = "\n".join(part.get("text", "") for part in answer.get("content", []))
            return json.dumps({"error": text}) if answer.get("isError") else text
        tools, number, cursor = [], 2, None
        while True:
            page = ask(number, "tools/list", {"cursor": cursor} if cursor else {})
            tools += page["tools"]
            number, cursor = number + 1, page.get("nextCursor")
            if not cursor:
                return tools
    except queue.Empty:
        raise Problem(f"{command[0]} did not answer within {timeout} seconds") from None
    except OSError:
        raise Problem(f"{command[0]} stopped before answering") from None
    except (AttributeError, KeyError, TypeError):
        raise Problem(f"{command[0]} answered in a form that this script does not know") from None
    finally:
        proc.kill()
        proc.wait()
        thread.join(timeout=5)
        proc.stdout.close()
        try:
            proc.stdin.close()
        except OSError:
            pass  # it had already stopped


def is_write(provider, tool):
    """A tool counts as a write unless there is evidence that it only reads."""
    known = {c["tool"]: c["access"] for c in PROVIDERS[provider]["capabilities"].values()}
    if provider == PY and tool["name"] in known:
        return known[tool["name"]] != "read"
    return (tool.get("annotations") or {}).get("readOnlyHint") is not True


def is_risky(tool):
    return bool(RISKY.search(tool["name"])) and "find" not in tool["name"] and \
        "list" not in tool["name"] or (tool.get("annotations") or {}).get("destructiveHint") is True


# ---- modes ----

def plan(mode, writes, writer, official):
    """Decide who may do what. Returns {provider: {writes, active}}."""
    if mode == "pyzotero":
        return {PY: {"writes": writes, "active": True}, "official": {"writes": False, "active": False}}
    if not official:
        raise Problem("no registered official server: use Zotero's own setup first, then pass --official NAME")
    if mode == "official":
        return {PY: {"writes": False, "active": False}, "official": {"writes": writes, "active": True}}
    return {PY: {"writes": writes and writer == PY, "active": True},
            "official": {"writes": writes and writer == "official", "active": True}}


def missing_capabilities(provider, tools):
    names = {t["name"] for t in tools}
    return sorted(key for key, cap in PROVIDERS[provider]["capabilities"].items()
                  if cap.get("required") and cap["tool"] not in names)


def pyzotero_exe():
    found = shutil.which("pyzotero-mcp")
    if not found and shutil.which("uv"):
        folder = subprocess.run(["uv", "tool", "dir", "--bin"], capture_output=True, text=True).stdout.strip()
        found = shutil.which("pyzotero-mcp", path=folder) if folder else None
    if not found:
        raise Problem("pyzotero-mcp is not installed")
    return str(Path(found).absolute())


def desired(mode, writes, writer, official, exe):
    """The wanted view of each server, the same for both clients."""
    roles, wanted = plan(mode, writes, writer, official), {}
    pyz = roles[PY]
    args = ["--enable-writes"] if pyz["writes"] else []
    command = exe or next((v["command"] for v in (c.view(PY) for c in CLIENTS)
                           if v and Path(v["command"]).exists()), None) or pyzotero_exe()
    tools = list_tools([command, *args])
    lacking = missing_capabilities(PY, tools) if pyz["writes"] else []
    if lacking:
        raise Problem("this Pyzotero lacks: " + ", ".join(lacking))
    wanted[PY] = {"command": command, "args": args, "active": pyz["active"],
                  "deny": ["merge_items"]}
    if official:
        views = {c.name: c.view(official) for c in CLIENTS}
        absent = [name for name, view in views.items() if view is None]
        if absent and roles["official"]["active"]:
            raise Problem(f"{official} is not registered in: {', '.join(absent)}")
        for name, view in views.items():
            if view is None:
                continue
            entry = {"command": view["command"], "args": view["args"], "deny": view["deny"],
                     "active": roles["official"]["active"]}
            if entry["active"]:
                tools = list_tools([view["command"], *view["args"]])
                lacking = missing_capabilities("official", tools)
                if mode == "official" and lacking:
                    raise Problem(f"the official server lacks: {', '.join(lacking)}")
                entry["deny"] = sorted(t["name"] for t in tools if is_risky(t) or
                                       (is_write("official", t) and not roles["official"]["writes"]))
            wanted.setdefault(official, {})[name] = entry
    return wanted


def view_for(wanted, server, client):
    entry = wanted[server]
    return entry if "command" in entry else entry.get(client.name)


def verify(wanted, official):
    """Start every active server exactly as configured and check who can write."""
    writers = {}
    for client in CLIENTS:
        for server in wanted:
            view = client.view(server)
            if view_for(wanted, server, client) is None:
                continue
            if view is None:
                raise Problem(f"{client.name} does not have {server}")
            if not view["active"]:
                continue
            provider = "official" if server == official else PY
            usable = [t for t in list_tools([view["command"], *view["args"]]) if t["name"] not in view["deny"]]
            if any(is_risky(t) for t in usable):
                raise Problem(f"{client.name} can still delete or merge through {server}")
            if any(is_write(provider, t) for t in usable):
                writers.setdefault(client.name, []).append(server)
    if any(len(found) > 1 for found in writers.values()):
        raise Problem("two providers can write")
    if len({tuple(writers.get(c.name, [])) for c in CLIENTS}) > 1:
        raise Problem("the two clients do not have the same writer")
    return next(iter(writers.values()), ["none"])[0]


def snapshot(servers):
    """Private copy of the settings: targeted entries for rollback, whole files for emergencies."""
    folder = state_dir() / "backups" / dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    for part in (state_dir(), folder.parent, folder):
        part.chmod(0o700)
    managed = {"servers": {s: {c.name: c.save(s) for c in CLIENTS} for s in servers},
               "state": read_json(state_dir() / "state.json")}
    write_private(folder / "managed.json", json.dumps(managed, indent=2))
    for path in (codex_file(), *claude_files()):
        if path.exists():
            copy = folder / (path.parent.name.lstrip(".") + "-" + path.name.lstrip("."))
            shutil.copyfile(path, copy)
            copy.chmod(0o600)
    return folder


def restore(folder):
    managed = read_json(folder / "managed.json")
    if not managed:
        raise Problem(f"no saved settings in {folder}")
    for server, saved in managed["servers"].items():
        for client in CLIENTS:
            client.restore(server, saved[client.name])
    write_private(state_dir() / "state.json", json.dumps(managed["state"], indent=2))


def switch(args):
    state = read_json(state_dir() / "state.json")
    official = args.official or state.get("official")
    writes = args.writes == "on" if args.writes else state.get("writes", False)
    writer = args.writer or state.get("writer") or PY
    if args.writer and args.mode != "hybrid":
        raise Problem("--writer applies only to hybrid")
    writer = writer if writer in (PY, "official") else PY
    wanted = desired(args.mode, writes, writer, official, args.exe)
    changes = [f"{c.name}: {s}" for s in wanted for c in CLIENTS
               if view_for(wanted, s, c) and c.view(s) != view_for(wanted, s, c)]
    for server in wanted:
        for client in CLIENTS:
            view = view_for(wanted, server, client)
            if view:
                print(f"  {client.name:7}{server:16}{'active' if view['active'] else 'inactive':10}"
                      f"args {view['args']}  blocked {view['deny']}")
    if args.dry_run:
        print("Would change: " + (", ".join(changes) or "nothing"))
        return 0
    if not changes:
        print(f"Already in {args.mode} mode. Nothing changed. Writer: {verify(wanted, official)}.")
        return 0
    folder = snapshot(wanted)
    try:
        for server in wanted:
            for client in CLIENTS:
                view = view_for(wanted, server, client)
                if view and client.view(server) != view:
                    client.apply(server, view)
        found = verify(wanted, official)
    except (Problem, OSError, subprocess.TimeoutExpired) as error:
        restore(folder)
        raise Problem(f"{error}. The previous settings are back in both clients.") from None
    state = {"mode": args.mode, "writes": writes, "writer": "official" if found == official else found,
             "official": official, "verified": dt.date.today().isoformat(), "backup": str(folder)}
    write_private(state_dir() / "state.json", json.dumps(state, indent=2))
    print(f"Changed: {', '.join(changes)}. Mode {args.mode}, writer {found}. Backup: {folder}")
    print("Close and reopen running Codex and Claude Code sessions: they keep the old tools until then.")
    return 0


def rollback(args):
    folders = sorted((state_dir() / "backups").glob("*/managed.json"))
    if not args.to and not folders:
        raise Problem("there is no earlier setting to go back to")
    folder = Path(args.to) if args.to else folders[-1].parent
    servers = read_json(folder / "managed.json").get("servers", {})
    now = snapshot(servers)
    restore(folder)
    print(f"Restored {', '.join(servers)} from {folder}. To undo this: rollback --to \"{now}\"")
    return 0


# ---- status ----

def version(name, *args):
    path = shutil.which(name)
    if not path:
        return name, None, None
    try:
        done = subprocess.run([path, *(args or ("--version",))], capture_output=True, text=True, timeout=20)
        text = (done.stdout or done.stderr).strip().splitlines()
        return name, path, text[0] if text else "?"
    except (OSError, subprocess.TimeoutExpired):
        return name, path, "no answer"


def fetch(url, data=None):
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"} if data else {})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=5) as reply:
            return reply.status, dict(reply.headers), reply.read()
    except urllib.error.HTTPError as error:
        with error:
            return error.code, dict(error.headers), b""
    except OSError as error:
        # A sandbox that forbids the call says nothing about Zotero itself.
        fenced = isinstance(getattr(error, "reason", error), PermissionError) or \
            os.environ.get("CODEX_SANDBOX_NETWORK_DISABLED")
        return "blocked" if fenced else None, {}, b""


def zotero_status(host=HOST):
    ping, headers, _ = fetch(host + "/connector/ping")
    if ping == "blocked":
        return {"running": "unknown", "version": None, "local_access": "not checked",
                "can_write_locally": "unknown", "better_bibtex_answering": None}
    api, _, _ = fetch(host + "/api/")
    release = headers.get("X-Zotero-Version")
    bbt = None
    if ping:
        call = json.dumps({"jsonrpc": "2.0", "method": "api.ready", "id": 1}).encode()
        code, _, body = fetch(host + "/better-bibtex/json-rpc", call)
        bbt = json.loads(body).get("result", {}).get("betterbibtex") if code == 200 else None
    return {"running": bool(ping), "version": release,
            "local_access": {200: "on", 403: "off"}.get(api, "unreachable" if api is None else str(api)),
            "can_write_locally": bool(release) and int(release.split(".")[0]) >= 10,
            "better_bibtex_answering": bbt}


def plugins():
    system = platform.system()
    base = {"Darwin": home() / "Library/Application Support/Zotero",
            "Windows": Path(os.environ.get("APPDATA", home())) / "Zotero/Zotero"}.get(system, home() / ".zotero/zotero")
    found = []
    for path in sorted(base.glob("Profiles/*/extensions.json")):
        for addon in read_json(path).get("addons", []):
            if re.search(r"better-?bibtex|Knowledge4Zotero", addon.get("id", ""), re.I):
                found.append({"name": (addon.get("defaultLocale") or {}).get("name"),
                              "version": addon.get("version"), "active": addon.get("active")})
    return found


def skill_links():
    folders = {"codex": home() / ".agents/skills", "claude": home() / ".claude/skills"}
    result = {}
    for client, folder in folders.items():
        row = {}
        for name in RACA:
            path = folder / name
            row[name] = ("missing" if not path.exists() else
                         "linked" if path.resolve() == SKILLS / name else "another copy")
        row["quarto-authoring"] = "present" if (folder / "quarto-authoring/SKILL.md").exists() else "missing"
        others = [p.name for p in folder.glob("*zotero*") if p.name not in RACA] if folder.exists() else []
        result[client] = {"skills": row, "other_zotero_skills": others}
    # A plugin that is switched off keeps its files, so the files alone do not show that it competes.
    switches = Codex().settings().get("plugins", {})
    cache = codex_file().parent / "plugins/cache"
    result["codex"]["zotero_plugins"] = sorted({
        p.parent.name + "/" + p.name for p in cache.glob("*/*zotero*")
        if switches.get(f"{p.name}@{p.parent.name}", {}).get("enabled", True)})
    return result


def connections():
    result = {}
    for client in CLIENTS:
        names = client.servers() if client.name == "codex" else read_json(claude_files()[0]).get("mcpServers", {})
        result[client.name] = {n: client.view(n) for n in names if "zotero" in n.lower()}
        for view in result[client.name].values():
            view["command_found"] = bool(view["command"] and shutil.which(view["command"]))
    result["project_files_here"] = [n for n in (".mcp.json", ".codex/config.toml") if Path(n).exists()
                                    and "zotero" in Path(n).read_text(encoding="utf-8", errors="replace").lower()]
    return result


def host():
    remote = [n for n in ("SSH_CONNECTION", "WSL_DISTRO_NAME", "CODESPACES", "REMOTE_CONTAINERS") if os.environ.get(n)]
    if Path("/.dockerenv").exists():
        remote.append("container")
    return {"system": f"{platform.system()} {platform.release()} {platform.machine()}", "remote_signs": remote}


def gaps(report):
    """Plain sentences, one per thing that is missing or odd."""
    found = [f"{name} is not installed" for name, tool in report["programs"].items() if not tool["path"]]
    zotero, conns = report["zotero"], report["connections"]
    if zotero["running"] == "unknown":
        found.append("Zotero was not checked: this session's sandbox blocks its address. "
                     "Run the same command again with approval to leave the sandbox")
    elif not zotero["running"]:
        found.append("Zotero is not running, so the library cannot be reached")
    elif zotero["local_access"] != "on":
        found.append("Zotero refuses other programs: turn on Settings > Advanced > Miscellaneous > "
                     "Allow other applications on this computer to communicate with Zotero")
    if not any("bibtex" in (p["name"] or "").lower() and p["active"] for p in report["plugins"]):
        found.append("Better BibTeX is not active")
    active = {}
    for client in ("codex", "claude"):
        rows = conns[client]
        if not rows:
            found.append(f"{client} has no Zotero connection")
        for name, view in rows.items():
            if not view["command_found"]:
                found.append(f"{client}: the program behind {name} is missing")
            if name == PY and "merge_items" not in view["deny"]:
                found.append(f"{client}: merge_items is not blocked")
            if "--enable-deletes" in view["args"]:
                found.append(f"{client}: {name} can delete items for good")
        active[client] = sorted((n, tuple(v["args"]), tuple(v["deny"])) for n, v in rows.items() if v["active"])
        for name, how in report["skills"][client]["skills"].items():
            if how not in ("linked", "present"):
                found.append(f"{client}: skill {name} is {how}")
        others = report["skills"][client]["other_zotero_skills"] + report["skills"][client].get("zotero_plugins", [])
        if others:
            found.append(f"{client}: another Zotero skill or plugin may compete: {', '.join(others)}")
    if conns["codex"] and conns["claude"] and active["codex"] != active["claude"]:
        found.append("the two clients have different Zotero connections")
    writes = any("--enable-writes" in v["args"] for c in ("codex", "claude") for v in conns[c].values() if v["active"])
    if writes and not report["write_key_stored"]:
        found.append("writing is on but Zotero has not granted a stored key yet: run pyzotero authorize")
    if conns["project_files_here"]:
        found.append("this folder has its own Zotero connection: " + ", ".join(conns["project_files_here"]))
    return found


def status(args):
    names = ("git", "bash", "uv", "codex", "claude", "quarto", "pyzotero", "pyzotero-mcp")
    with concurrent.futures.ThreadPoolExecutor() as pool:
        # pyzotero-mcp has no version option; pyzotero comes from the same package.
        jobs = [pool.submit(version, n, *(("--help",) if n == "pyzotero-mcp" else ())) for n in names]
        jobs.append(pool.submit(version, "quarto", "pandoc", "--version"))
        done = [job.result() for job in jobs]
    programs = {name: {"path": path, "version": text} for name, path, text in done[:-1]}
    if programs["pyzotero-mcp"]["path"]:
        programs["pyzotero-mcp"]["version"] = programs["pyzotero"]["version"]
    programs["pandoc (inside quarto)"] = {"path": done[-1][1], "version": done[-1][2]}
    config = Path(os.environ.get("XDG_CONFIG_HOME") or home() / ".config")
    report = {"checked": dt.datetime.now().isoformat(timespec="seconds"), "host": host(), "programs": programs,
              "zotero": zotero_status(), "plugins": plugins(),
              "write_key_stored": (config / "pyzotero/local-api-key.json").exists(),
              "connections": connections(), "skills": skill_links(),
              "recorded": {k: v for k, v in read_json(state_dir() / "state.json").items() if k != "backup"}}
    report["gaps"] = gaps(report)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    print(f"System: {report['host']['system']}" + (f"  (remote: {report['host']['remote_signs']})"
                                                   if report["host"]["remote_signs"] else ""))
    for name, tool in programs.items():
        print(f"  {name:24}{tool['version'] or 'missing':40}{tool['path'] or ''}")
    zotero = report["zotero"]
    print(f"Zotero: running {zotero['running']}, version {zotero['version']}, access {zotero['local_access']}, "
          f"write key stored {report['write_key_stored']}")
    for plugin in report["plugins"]:
        print(f"  plugin {plugin['name']} {plugin['version']} active {plugin['active']}")
    for client in ("codex", "claude"):
        for name, view in report["connections"][client].items():
            print(f"  {client}: {name} active {view['active']} args {view['args']} blocked {view['deny']}")
        print(f"  {client} skills: " + ", ".join(f"{k} {v}" for k, v in report["skills"][client]["skills"].items()))
    print(f"Recorded mode: {report['recorded'] or 'none'}")
    print("Gaps:" if report["gaps"] else "Gaps: none")
    for gap in report["gaps"]:
        print(f"  - {gap}")
    return 0


def tools_command(args):
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        raise Problem("give the server command after --")
    found = list_tools(command)
    if args.json:
        print(json.dumps(found, indent=2, ensure_ascii=False))
        return 0
    for tool in found:
        schema = tool.get("inputSchema", {})
        needed = schema.get("required", [])
        fields = ", ".join(k + ("*" if k in needed else "") for k in schema.get("properties", {}))
        print(f"{tool['name']}({fields})  {json.dumps(tool.get('annotations') or {})}")
    return 0


def call_command(args):
    """For resuming a request just after setup, while the session has no new tools yet.

    Takes a job name of the skills (add-identifier) or a tool name (add_by_identifier).
    """
    view = next(c for c in CLIENTS if c.name == args.client).view(args.server)
    if not view or not view["active"]:
        raise Problem(f"{args.client} has no active connection named {args.server}")
    jobs = PROVIDERS[PY if args.server == PY else "official"]["capabilities"]
    job = jobs.get(args.tool) or next((j for j in jobs.values() if j["tool"] == args.tool), None)
    tool = job["tool"] if job else args.tool
    if tool in view["deny"] or RISKY.search(tool) and is_risky({"name": tool}):
        raise Problem(f"{tool} is blocked")
    if not job:
        raise Problem(f"there is no job {tool}. The jobs are: {', '.join(jobs)}")
    return one_call([view["command"], *view["args"]], job, args.arguments)


def read_arguments(given):
    try:
        # Read standard input only when asked: an agent's shell may never close it.
        arguments = json.loads(sys.stdin.read() if given == "-" else given)
    except ValueError:
        raise Problem("the arguments are not valid JSON") from None
    if not isinstance(arguments, dict):
        raise Problem('the arguments must look like {"key": "ABCD2345"}')
    return arguments


def stop_on_error(answer, job):
    if job["access"] == "write" and not (answer and isinstance(answer, dict)):  # as Pyzotero answers every change
        raise Problem("this answer does not say whether the change was made. Look before repeating")
    if isinstance(answer, dict) and "error" in answer:
        raise Problem(f"{job['tool']} answered with an error. It takes: {job.get('args') or 'see the live tool list'}")
    counts = answer.get("counts") if isinstance(answer, dict) else None
    failed = isinstance(counts, dict) and counts.get("failed")
    if failed:
        raise Problem(f"{failed} of the entries failed. The answer has the status of each one; do not repeat the others")


def as_json(text):
    try:
        return json.loads(text)
    except ValueError:
        return text


def one_call(command, job, given):
    answer = list_tools(command, timeout=90, call=(job["tool"], read_arguments(given)))
    print(answer)
    stop_on_error(as_json(answer), job)
    return 0


GROUP_NEXT = """
To search a group, use this command again; the session's own Zotero tools see only the personal library:
  zotero_env.py group "NAME" search '{"query": "poverty", "limit": 25}'
To change one, first read "Changing a group" in raca-zotero/references/shared-rules.md."""

# Pyzotero has no tool that takes a tag off a record, so this script does it, in my personal library too.
UNTAG = {**PROVIDERS[PY]["capabilities"]["edit"], "args": "key*, tags* (exact names)"}
# Through edit these would replace a whole list, make half a link, or put the record in the trash.
NOT_THROUGH_EDIT = {"tags": "use tag and untag", "collections": "use file, unfile and move",
                    "relations": "use relate", "key": "a record keeps its key",
                    "version": "this script reads it", "deleted": "the trash is for the owner, in Zotero"}
SAME_EVERYWHERE = ("item-fields is the same for every library, and this command does not have it: use the session's "
                   "own Zotero tool, or zotero_env.py call CLIENT pyzotero item-fields. Pyzotero has it only while "
                   "changes are allowed")
# The kinds of the arguments of a change. All others are text.
KINDS = {"fields": (dict, "an object"), "attach_pdf": (bool, "true or false"), "is_html": (bool, "true or false"),
         **dict.fromkeys(("collections", "creators", "identifiers", "link", "tags", "unlink"), (list, "a list"))}
# What each change of an existing record touches. The other changes only create something.
OLD_VALUES = {"tag": ["tags"], "untag": ["tags"], "file": ["collections"], "unfile": ["collections"],
              "move": ["collections"], "edit-note": ["note"], "relate": ["relations"], "edit-collection": ["name", "parent"]}
# Zotero updates an existing record when a "new" one has its key. Type, creators, tags and collections have arguments
# of their own: given twice, one of the two is lost. The rest would carry my dates along, or use the trash.
NOT_IN_A_NEW_RECORD = {"key", "version", "itemType", "creators", "collections", "relations", "tags", "dateAdded",
                       "dateModified", "deleted"}
# Pyzotero stops at 100 collections when no limit is given, and does not say so. Zotero itself has no limit.
ALL = 100000


def group_libraries(host=HOST):
    """My group libraries as {number: name}."""
    code, _, body = fetch(host + "/api/users/0/groups")
    if code != 200:
        why = {"blocked": "this sandbox blocks Zotero's local address", None: "Zotero is closed",
               403: "Zotero refuses other programs"}.get(code, f"Zotero answered {code}")
        raise Problem(f"cannot list the group libraries: {why}")
    try:
        return {str(g["id"]): "" + g["data"]["name"] for g in json.loads(body)}
    except (KeyError, TypeError, ValueError):
        raise Problem("cannot list the group libraries: Zotero answered in a form that this script does not know") from None


def find_group(name, full_name=False):
    """The number and name of the one group that fits. Part of a name is enough only for reading."""
    groups, wanted = group_libraries(), name.casefold()
    found = [n for n, label in groups.items() if wanted in (n, label.casefold())]
    if not found and not full_name:
        found = [n for n, label in groups.items() if wanted in label.casefold()]
    if len(found) != 1:
        fits = ", ".join(f"{groups[n]} ({n})" for n in found or groups)
        why = "several groups fit" if found else "no group has the full name" if full_name else "no group is called"
        raise Problem(f"{why} {name!r}: {fits}")
    return found[0], groups[found[0]]


def group_jobs(access):
    return {k: j for k, j in PROVIDERS[PY]["capabilities"].items() if j["access"] == access}


def group_command(args):
    """Reading only: Pyzotero is started for one group without its write tools."""
    if not args.name:
        for number, name in sorted(group_libraries().items(), key=lambda g: g[1].casefold()):
            print(f"{number:>10}  {name}")
        print(GROUP_NEXT)
        return 0
    number, _ = find_group(args.name)
    if args.tool == "item-fields":  # Pyzotero offers it only together with its write tools
        raise Problem(SAME_EVERYWHERE)
    jobs = {k: j for k, j in group_jobs("read").items() if k != "item-fields"}
    if args.tool not in jobs:
        raise Problem(f"this command only reads a group. Its jobs are: {', '.join(jobs)}")
    code = one_call([args.exe or pyzotero_exe(), "--group", number], jobs[args.tool], args.arguments)
    if args.tool == "collections":
        print(GROUP_NEXT, file=sys.stderr)  # apart from the answer, which is JSON
    return code


def group_record(command, key, collection=False, timeout=90):
    """The present data of one record or collection."""
    reader = PROVIDERS[PY]["capabilities"]["collections" if collection else "get-item"]["tool"]
    answer = as_json(list_tools(command, timeout=timeout, call=(reader, {"limit": ALL} if collection else {"key": key})))
    if collection and isinstance(answer, list):
        answer = next(({"key": key, "data": row} for row in answer if row.get("id") == key), None)
    # Pyzotero finds a key written in small letters too, but then writes to it as another one.
    if isinstance(answer, dict) and answer.get("key") == key and isinstance(answer.get("data"), dict) and \
            answer["data"].get("key", key) == key:
        return answer["data"]
    why = f" Zotero answered: {answer['error']}" if isinstance(answer, dict) and "error" in answer else ""
    raise Problem(f"nothing was changed: {key!r} could not be read in this library.{why} "
                  f"The job {'collections' if collection else 'search'} shows the exact keys")


def files_of(command, key):
    """Title and file name of a record's files. Zotero itself may change both after a change of the record."""
    children = PROVIDERS[PY]["capabilities"]["children"]["tool"]
    try:
        answer = as_json(list_tools(command, timeout=20, call=(children, {"key": key})))
        if not isinstance(answer, list):
            return "could not be read"
        rows = [row["data"] for row in answer if row["data"].get("filename")]
        return {row["key"]: {"title": row.get("title"), "filename": row["filename"]} for row in rows}
    except (Problem, AttributeError, KeyError, TypeError):
        return "could not be read"


def check_arguments(job, spec, arguments):
    """Refuse what does not fit the job. Pyzotero would convert it, or ignore it, and then change something else
    than this script looked at and showed."""
    parts = [part.strip() for part in re.sub(r"\([^)]*\)", "", spec).split(",")]
    names = [name for part in parts for name in part.split(" or ")]
    given = {k: v for k, v in arguments.items() if v is not None}
    wrong = [f"{k} is not one of its arguments" for k in given if k not in [name.rstrip("*") for name in names]]
    wrong += [f"{name[:-1]} is missing" for name in names if name.endswith("*") and
              not given.get(name[:-1]) and not (name == "content*" and given.get("content") == "")]
    wrong += [f"give {part}, and only one" for part in parts if " or " in part and
              sum(bool(given.get(name)) for name in part.split(" or ")) != 1]
    for k, v in given.items():
        kind, words = KINDS.get(k, (str, "text"))
        part = dict if k == "creators" else str
        if not isinstance(v, kind):
            wrong.append(f"{k} must be {words}")
        elif kind is list and not all(isinstance(one, part) and one for one in v):
            wrong.append(f"every part of {k} must be {'an object' if part is dict else 'text'}")
    if wrong:
        raise Problem(f"nothing was changed. {'; '.join(wrong)}. {job} takes: {spec}")
    return given


def without_tags(data, gone):
    """The tags of a record without the named ones. The others keep their kind (typed by hand or automatic)."""
    tags = data.get("tags") or []
    names = [t["tag"] for t in tags]
    unknown = [tag for tag in gone if tag not in names]
    if unknown:
        raise Problem(f"nothing was changed. The record does not have {unknown}. Its tags: {names}")
    return [t for t in tags if t["tag"] not in gone]


def prepare_change(command, job, arguments):
    """Returns the old values, the tool, its arguments, and the records it touches as they are now.

    The old values are None if the job only creates something.
    """
    tool = UNTAG["tool"] if job == "untag" else PROVIDERS[PY]["capabilities"][job]["tool"]
    arguments = check_arguments(job, UNTAG["args"] if job == "untag" else
                                PROVIDERS[PY]["capabilities"][job]["args"], arguments)
    given, key = arguments.get("fields", {}), arguments.get("key") or arguments.get("item_key")
    if arguments.get("if_exists") == "file":
        # Pyzotero would pick the record by its title and change it without showing the old values.
        raise Problem('in a group, leave out if_exists: "file". A record that exists comes back with its key; '
                      "check that it is the same work, then use the jobs file and tag")
    wrong = sorted(NOT_IN_A_NEW_RECORD.intersection(given)) if job == "create" else []
    if wrong:
        raise Problem(f"a new record cannot have these fields: {', '.join(wrong)}. "
                      f"create takes: {PROVIDERS[PY]['capabilities'][job]['args']}. Nothing was changed")
    refused = [f"{f} ({why})" for f, why in NOT_THROUGH_EDIT.items() if f in given] if job == "edit" else []
    if refused:
        raise Problem(f"nothing was changed. edit does not take: {', '.join(refused)}")
    fields = list(given) if job == "edit" else OLD_VALUES.get(job)
    if fields is None:
        return None, tool, arguments, {}
    if job == "relate":  # it changes the records on both sides
        records = {k: group_record(command, k)
                   for k in (key, *(arguments.get("link") or []), *(arguments.get("unlink") or []))}
        return {k: {"relations": data.get("relations"), "files": files_of(command, k)}
                for k, data in records.items()}, tool, arguments, records
    data = group_record(command, key, collection=job == "edit-collection")
    before = {field: data.get(field) for field in fields}
    if job == "edit-collection":
        return before, tool, arguments, {}
    if job in ("edit", "edit-note", "untag"):
        # These replace something. With the version just read, Zotero refuses if somebody changed the record since.
        if job == "edit-note" and data.get("itemType") != "note":
            raise Problem(f"nothing was changed: {key} is not a note")
        new = given if job == "edit" else {"tags": without_tags(data, arguments["tags"])} if job == "untag" else \
            {"note": arguments["content"] if arguments.get("is_html") else note_html(arguments["content"])}
        tool = UNTAG["tool"]
        arguments = {"key": key, "fields": {**new, "version": data["version"]}}
    if job == "edit" and data.get("itemType") not in ("note", "attachment", "annotation"):
        before["files"] = files_of(command, key)
    records = {key: data}
    if job == "edit" and given.get("parentItem"):
        # Zotero takes a note or file out of its collections when it gets a parent, and files the parent there.
        # Nothing else that I allow makes it save a second record (Zotero 11, item.js).
        parent = given["parentItem"]
        records[parent] = group_record(command, parent)
        before.update({"collections": data.get("collections"), "parent": {parent: {"collections": records[parent].get("collections")}}})
    return before, tool, arguments, records


def plain(field, value):
    """A value in the form in which the sent one and the saved one must be equal. Zotero writes numbers as text, one
    space for several, accents in one form, hyphens in an ISBN and tags in its own order, and leaves out what is
    empty. Nothing else counts as equal: whether another difference is a loss, only a reader can say."""
    if value is None or value is False or value in ([], {}):
        return ""
    if isinstance(value, list):
        parts = [json.dumps(plain(field, part), sort_keys=True) for part in value]
        return sorted(parts) if field == "tags" else parts
    if isinstance(value, dict):
        return {k: plain(k, v) for k, v in value.items() if v}
    text = " ".join(unicodedata.normalize("NFC", str(value)).split())
    return re.sub(r"[ -]", "", text) if field == "ISBN" else text


def look_again(command, records, touched, sent):
    """Reads the records of a change once more. Returns up to three parts of the report:

    also_changed  what differs besides the touched fields. Zotero tidies a record whenever a program changes it:
                  it may move a line of Extra to a field of its own.
    not_as_sent   values that are not saved as they were sent. Zotero drops or changes a value that does not fit its
                  field, the old one is gone too, and the answer is a success all the same.
    not_confirmed the records that could not be read.
    Never raises: the change was sent already, so the old values must be shown in any case.
    """
    found = {"also_changed": {}, "not_as_sent": {}, "not_confirmed": []}
    for key, old in records.items():
        try:
            now = group_record(command, key, timeout=20)
        except Problem:
            found["not_confirmed"].append(key)
            continue
        other = {f: {"before": old.get(f), "now": now.get(f)} for f in sorted({*old, *now})
                 if old.get(f) != now.get(f) and f not in (*touched, "version", "dateModified")} if old else {}
        if other:
            found["also_changed"][key] = other
        wrong = {f: {"sent": v, "now": now.get(f)} for f, v in sent.get(key, {}).items()
                 if f != "version" and plain(f, v) != plain(f, now.get(f))}
        if wrong:
            found["not_as_sent"][key] = wrong
    return {name: part for name, part in found.items() if part}


def note_html(text):
    """Plain text as a note, exactly as Pyzotero's own note tools write it."""
    parts = [part.strip() for part in text.strip().split("\n\n") if part.strip()]
    return "".join("<p>" + "<br>".join(map(html.escape, part.splitlines())) + "</p>" for part in parts)


def group_change_command(args):
    """One change in one group. Other people use a group and Zotero has no undo, so show the old values.

    Merging, deleting and the trash are not among the jobs. The registered connections stay on the
    personal library, where only untag works through here.
    """
    if args.tool == "item-fields":
        raise Problem(SAME_EVERYWHERE)
    recorded = read_json(state_dir() / "state.json")
    if not recorded.get("writes") or recorded.get("writer") != PY:
        raise Problem("the setup does not let Pyzotero change my libraries")
    jobs = {**group_jobs("write"), "untag": UNTAG}
    if args.tool not in jobs:
        raise Problem(f"the changes in a group are: {', '.join(jobs)}")
    reading, name = [args.exe or pyzotero_exe()], "personal"
    if args.name.casefold() != name:
        number, name = find_group(args.name, full_name=True)
        reading += ["--group", number]
    elif name in map(str.casefold, group_libraries().values()):
        raise Problem("a group has the name personal too. Use its number for the group; "
                      "in the owner's own library, take the tag off in Zotero")
    elif args.tool != "untag":
        raise Problem("in my personal library this command only has untag. The session's own Zotero tools do the rest")
    given = read_arguments(args.arguments)
    try:
        before, tool, arguments, records = prepare_change(reading, args.tool, given)
    except (AttributeError, KeyError, TypeError):
        raise Problem("nothing was changed: Pyzotero describes the record in a form that this script does not know. "
                      "Its version may be new: run zotero_env.py status") from None
    report = {"group": name, "before": before, "answer": "none: look before repeating"}
    try:
        answer = report["answer"] = as_json(list_tools([*reading, "--enable-writes"], timeout=90, call=(tool, arguments)))
        # A call that failed may still have changed something: relate writes to one record after the other.
        failed = not (answer and isinstance(answer, dict)) or "error" in answer
        touched, sent = OLD_VALUES.get(args.tool, ()), {}
        if failed:
            touched = ()
        elif args.tool == "create":  # nothing to compare with, only what was sent
            records = {str(answer.get("created")): None}
            sent = {key: {"itemType": arguments["item_type"], "creators": arguments.get("creators", []),
                          **arguments.get("fields", {})} for key in records}
        elif tool == UNTAG["tool"]:
            touched, sent = arguments["fields"], {arguments["key"]: arguments["fields"]}
        found = look_again(reading, records, touched, sent)
        if failed and "also_changed" in found:
            found["differs_now"] = found.pop("also_changed")
        report.update(found)
    finally:  # a lost answer must not hide the old values
        print(json.dumps(report, indent=2, ensure_ascii=False))
    stop_on_error(answer, jobs[args.tool])
    if "not_as_sent" in report:
        raise Problem("the change was made, but not every value is saved as it was sent. Compare them in not_as_sent: was "
                      "something lost, or is it the same in another form? The old values are in before. Do not send "
                      "the same again")
    if "not_confirmed" in report:
        raise Problem("the change was answered as made, but nobody has seen it: the records in not_confirmed could not be "
                      "read again. Read them before anything else, and do not send the same again")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(required=True)
    p = sub.add_parser("status")
    p.add_argument("--json", action="store_true")
    p.set_defaults(run=status)
    p = sub.add_parser("tools")
    p.add_argument("--json", action="store_true")
    p.add_argument("command", nargs=argparse.REMAINDER)
    p.set_defaults(run=tools_command)
    p = sub.add_parser("switch")
    p.add_argument("mode", choices=("pyzotero", "hybrid", "official"))
    p.add_argument("--writes", choices=("on", "off"), help="default: as recorded, or off")
    p.add_argument("--writer", choices=(PY, "official"), help="hybrid only: the one provider that may write")
    p.add_argument("--official", metavar="NAME", help="name under which Zotero registered its own server")
    p.add_argument("--exe", help="full path of pyzotero-mcp, if it is not found")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(run=switch)
    p = sub.add_parser("rollback")
    p.add_argument("--to", metavar="FOLDER")
    p.set_defaults(run=rollback)
    p = sub.add_parser("call")
    p.add_argument("client", choices=("codex", "claude"))
    p.add_argument("server")
    p.add_argument("tool", metavar="job")
    p.add_argument("arguments", nargs="?", default="{}", help="JSON, or - for standard input")
    p.set_defaults(run=call_command)
    p = sub.add_parser("group")
    p.add_argument("name", nargs="?", help="name, part of the name, or number")
    p.add_argument("tool", metavar="job", nargs="?", default="collections")
    p.add_argument("arguments", nargs="?", default="{}", help="JSON, or - for standard input")
    p.add_argument("--exe", help="full path of pyzotero-mcp, if it is not found")
    p.set_defaults(run=group_command)
    p = sub.add_parser("group-change")
    p.add_argument("name", help="full name or number; personal for untag in my own library")
    p.add_argument("tool", metavar="job")
    p.add_argument("arguments", help="JSON, or - for standard input")
    p.add_argument("--exe", help="full path of pyzotero-mcp, if it is not found")
    p.set_defaults(run=group_change_command)
    args = parser.parse_args()
    try:
        return args.run(args)
    except Problem as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
