#!/usr/bin/env python3
"""Offline tests of the setup helper: pretend servers and throwaway settings.

Run: python3 test_setup.py
The real codex and claude commands edit only the throwaway settings. Tests
that need the claude command are skipped where it is missing.
"""

import http.server
import io
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import threading
import tomllib
import unittest
from unittest.mock import Mock, patch

import zotero_env as env

FAKE = str(Path(__file__).with_name("fake_zotero.py"))
CODEX_START = 'model = "x"\n\n# a comment\n[mcp_servers.other]\ncommand = "keep"\n\n[projects."/a b"]\ntrust_level = "trusted"\n'
GROUPS = {"11": "Team A", "12": "Team A and B", "13": "Libros"}


def run(*argv):
    with patch.object(sys, "argv", ["zotero_env.py", *argv]), open(os.devnull, "w") as quiet, \
            patch.object(sys, "stdout", quiet), patch.object(sys, "stderr", quiet):
        return env.main()


@unittest.skipUnless(shutil.which("claude"), "the claude command is not installed")
class Switching(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(prefix="raca zotero ")  # a path with a space on purpose
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.root = root
        for name in ("codex", "claude", "bin", "home"):
            (root / name).mkdir()
        (root / "codex/config.toml").write_text(CODEX_START)
        (root / "claude/settings.json").write_text('{"model": "y", "permissions": {"deny": ["Read(x)"]}}')
        (root / "claude/.claude.json").write_text('{"mcpServers": {"other": {"type": "http", "url": "http://x"}}}')
        (root / "library.json").write_text('{"collections": [], "items": []}')
        settings = {"CODEX_HOME": str(root / "codex"), "CLAUDE_CONFIG_DIR": str(root / "claude"),
                    "XDG_CONFIG_HOME": str(root / "home"), "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
        patcher = patch.dict(os.environ, settings)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.exe = self.program("pyzotero-mcp", "--library", str(root / "library.json"))

    def program(self, name, *extra):
        path = self.root / "bin" / name
        quoted = " ".join(f"'{part}'" for part in (sys.executable, FAKE, *extra))
        path.write_text(f'#!/bin/sh\nexec {quoted} "$@"\n')
        path.chmod(0o755)
        return str(path)

    def add_official(self, *extra):
        path = self.program("official", "--official", *extra)
        for client, entry in zip(env.CLIENTS, ({"command": path}, {"entry": {"type": "stdio", "command": path,
                                                                             "args": []}, "rules": []})):
            client.restore("zotero", entry)

    def settings(self):
        claude = json.loads((self.root / "claude/.claude.json").read_text())["mcpServers"]
        return (tomllib.loads((self.root / "codex/config.toml").read_text()), claude,
                json.loads((self.root / "claude/settings.json").read_text()))

    def views(self, server):
        return [client.view(server) for client in env.CLIENTS]

    def test_install_then_repeat_then_rollback(self):
        before = self.settings()
        self.assertEqual(run("switch", "pyzotero", "--writes", "on", "--exe", self.exe), 0)
        for view in self.views("pyzotero"):
            self.assertEqual(view, {"command": self.exe, "args": ["--enable-writes"], "deny": ["merge_items"], "active": True})
        after = self.settings()
        self.assertEqual(after[0]["mcp_servers"]["other"], {"command": "keep"})
        self.assertIn("# a comment", (self.root / "codex/config.toml").read_text())
        self.assertIn("Read(x)", after[2]["permissions"]["deny"])
        self.assertIn("other", after[1])
        files = [(p, p.stat().st_mtime_ns) for p in sorted(self.root.rglob("*")) if p.is_file() and "claude/." not in str(p)]
        self.assertEqual(run("switch", "pyzotero"), 0)
        self.assertEqual(files, [(p, p.stat().st_mtime_ns) for p, _ in files])
        self.assertEqual(run("rollback"), 0)
        self.assertEqual(self.settings(), before)
        self.assertEqual(run("rollback"), 0)  # a second rollback undoes the first
        self.assertEqual(self.settings(), after)

    def test_one_call_uses_the_registered_connection_and_its_blocks(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        for tool, code in (("list_collections", 0), ("merge_items", 1), ("delete_item", 1),
                           ("collections", 0), ("merge", 1), ("get-item", 1), ("help", 1)):
            self.assertEqual(run("call", "codex", "pyzotero", tool), code)
        calls = (self.root / "library.json.calls").read_text().splitlines()
        self.assertEqual([json.loads(c)["tool"] for c in calls], ["list_collections", "list_collections", "get_item"])

    def test_the_reading_command_never_changes_a_group(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        with patch.object(env, "group_libraries", return_value=GROUPS), \
                patch.object(env, "one_call", wraps=env.one_call) as made:
            for name, job, code in (("team a", "search", 0), ("13", "collections", 0), ("libr", "search", 0),
                                    ("team", "search", 1), ("nobody", "search", 1),
                                    ("13", "add-identifier", 1), ("13", "tag", 1), ("13", "merge", 1)):
                self.assertEqual(run("group", name, job, "--exe", self.exe), code, (name, job))
        self.assertEqual([c.args[0][1:] for c in made.call_args_list],
                         [["--group", "11"], ["--group", "13"], ["--group", "13"]])

    def change(self, name, job, arguments):
        """Change the pretend group. Returns the exit code, the report and the tools that were called."""
        log, shown = self.root / "library.json.calls", io.StringIO()
        log.write_text("")
        with patch.object(env, "group_libraries", return_value=GROUPS), open(os.devnull, "w") as quiet, \
                patch.object(sys, "argv", ["x", "group-change", name, job, json.dumps(arguments), "--exe", self.exe]), \
                patch.object(sys, "stdout", shown), patch.object(sys, "stderr", quiet):
            code = env.main()
        return code, json.loads(shown.getvalue() or "null"), [json.loads(c)["tool"] for c in log.read_text().splitlines()]

    def pretend_group(self, **more):
        (self.root / "library.json").write_text(json.dumps({
            "collections": [{"key": "C1", "name": "Old name"}],
            "items": [{"key": "A1", "itemType": "book", "title": "Old", "tags": ["x"], "collections": ["C1"]},
                      {"key": "N1", "itemType": "note", "note": "their words"}], **more}))

    def test_a_group_change_shows_the_old_values(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        registered = self.settings()
        for job, arguments, before in (
                ("edit", {"key": "A1", "fields": {"title": "New", "date": "2020"}}, {"title": "Old", "date": None}),
                ("tag", {"key": "A1", "tags": ["y"]}, {"tags": ["x"]}),
                ("unfile", {"item_key": "A1", "collection_key": "C1"}, {"collections": ["C1"]}),
                ("edit-note", {"key": "N1", "content": "mine"}, {"note": "their words"}),
                ("new-collection", {"name": "Methods"}, None)):
            code, report, _ = self.change("team a", job, arguments)
            self.assertEqual((code, report["group"], report["before"]), (0, "Team A", before), job)
        self.assertEqual(self.settings(), registered)
        # The pretend server cannot rename a collection, but the old name must be there anyway.
        code, report, _ = self.change("11", "edit-collection", {"key": "C1", "name": "New name"})
        self.assertEqual((code, report["before"]), (1, {"name": "Old name", "parent": None}))
        saved = {i["key"]: i for i in json.loads((self.root / "library.json").read_text())["items"]}
        self.assertEqual((saved["A1"]["title"], saved["N1"]["note"]), ("New", "<p>mine</p>"))

    def test_a_group_change_never_overwrites_a_change_made_meanwhile(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        for job, arguments in (("edit", {"key": "A1", "fields": {"title": "New"}}), ("edit-note", {"key": "N1", "content": "mine"})):
            self.pretend_group(faults=[{"tool": "update_item", "call": 1, "kind": "human-edit"}])
            code, report, _ = self.change("Libros", job, arguments)
            saved = {i["key"]: i for i in json.loads((self.root / "library.json").read_text())["items"]}
            self.assertEqual((code, saved["A1"]["title"], saved["N1"]["note"]), (1, "Old", "their words"), job)
            self.assertIn("mismatch", report["answer"]["error"])

    def test_a_group_change_shows_every_record_it_touches(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        code, report, _ = self.change("Libros", "relate", {"key": "A1", "link": ["N1"]})
        self.assertEqual((code, report["before"]), (0, {"A1": {"relations": None}, "N1": {"relations": None}}))
        code, _, calls = self.change("Libros", "relate", {"key": "A1", "unlink": ["GONE"]})
        self.assertEqual((code, set(calls)), (1, {"get_item"}))
        # Adding must not change a record that Pyzotero finds by its title.
        for job, arguments in (("import", {"data": "@article{x, title={Old}}", "tags": ["y"]}),
                               ("add-identifier", {"identifiers": ["10.1/x"], "tags": ["y"]})):
            self.assertEqual(self.change("Libros", job, {**arguments, "if_exists": "file"}), (1, None, []), job)
        self.assertEqual(self.change("Libros", "import", {"data": "@article{x, title={Old}}", "tags": ["y"]})[0], 0)
        self.assertEqual(json.loads((self.root / "library.json").read_text())["items"][0]["tags"], ["x"])

    def test_a_new_record_in_a_group_is_always_new(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        copied = {"key": "A1", "version": 0, "title": "New", "tags": [{"tag": "private"}]}
        self.assertEqual(self.change("Libros", "create", {"item_type": "book", "fields": copied}), (1, None, []))
        code, report, _ = self.change("Libros", "create", {"item_type": "book", "fields": {"title": "New"}, "tags": ["shared"]})
        self.assertEqual((code, report["before"]), (0, None))
        self.assertEqual(json.loads((self.root / "library.json").read_text())["items"][0]["title"], "Old")

    def test_a_note_is_written_as_pyzotero_writes_it(self):
        for text, note in (("a\n\nb", "<p>a</p><p>b</p>"), ("a\nb < \"c\"", "<p>a<br>b &lt; &quot;c&quot;</p>"),
                           ("a\n \nb", "<p>a<br> <br>b</p>"), ("", "")):
            self.assertEqual(env.note_html(text), note)

    def test_a_refused_call_is_never_a_success(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        self.assertEqual(run("call", "codex", "pyzotero", "get-item", "{}"), 1)
        self.assertEqual(self.change("Libros", "new-collection", {})[0], 1)
        code, report, _ = self.change("Libros", "add-identifier", {"identifiers": ["10.1/unknown"]})
        self.assertEqual((code, report["answer"]["counts"]), (1, {"failed": 1}))
        self.assertEqual(self.change("Libros", "edit-note", {"key": "N1", "content": ""})[0], 0)
        for job, arguments in (("edit", {"key": "A1"}), ("edit-note", {"key": "N1"}), ("edit-note", {"key": "A1", "content": "x"})):
            self.assertEqual(self.change("Libros", job, arguments), (1, None, ["get_item"]), job)

    def test_a_group_change_needs_the_full_name_and_a_known_change(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        edit = {"key": "A1", "tags": ["y"]}
        for name, job, arguments, called in (
                ("libr", "tag", edit, []), ("team", "tag", edit, []), ("nobody", "tag", edit, []),
                ("13", "merge", {"keep_key": "A1", "duplicate_keys": ["N1"]}, []), ("13", "delete", {"key": "A1"}, []),
                ("13", "search", {}, []), ("13", "tag", ["A1", "y"], []), ("13", "tag", {"key": "PERSONAL", "tags": ["y"]}, ["get_item"])):
            code, _, calls = self.change(name, job, arguments)
            self.assertEqual((code, calls), (1, called), (name, job))
        self.assertEqual(self.change("Libros", "tag", edit)[2], ["get_item", "add_tags"])

    def test_a_group_change_respects_reading_only(self):
        run("switch", "pyzotero", "--exe", self.exe)
        self.pretend_group()
        self.assertEqual(self.change("Libros", "tag", {"key": "A1", "tags": ["y"]}), (1, None, []))

    def test_a_lost_answer_keeps_the_old_values(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group(faults=[{"tool": "add_tags", "call": 1, "kind": "lost-reply"}])
        code, report, _ = self.change("Libros", "tag", {"key": "A1", "tags": ["y"]})
        self.assertEqual((code, report["before"]), (1, {"tags": ["x"]}))
        real = env.list_tools
        with patch.object(env, "list_tools", side_effect=lambda command, **how: real(command, **how)
                          if "--enable-writes" not in command else (_ for _ in ()).throw(env.Problem("no answer"))):
            code, report, _ = self.change("Libros", "tag", {"key": "A1", "tags": ["z"]})
        self.assertEqual((code, report["before"]), (1, {"tags": ["x", "y"]}))
        self.assertIn("look before repeating", report["answer"])

    def test_a_call_waits_for_standard_input_only_when_asked(self):
        run("switch", "pyzotero", "--exe", self.exe)
        never_closed = Mock(**{"isatty.return_value": False, "read.side_effect": AssertionError("it would wait forever")})
        with patch.object(sys, "stdin", never_closed):
            self.assertEqual(run("call", "claude", "pyzotero", "search"), 0)
            self.assertEqual(run("call", "claude", "pyzotero", "search", '{"query": "a"}'), 0)
            self.assertEqual(run("call", "claude", "pyzotero", "search", "{broken"), 1)
        with patch.object(sys, "stdin", io.StringIO('{"query": "b"}')):
            self.assertEqual(run("call", "claude", "pyzotero", "search", "-"), 0)
        calls = (self.root / "library.json.calls").read_text().splitlines()
        self.assertEqual([json.loads(c)["args"] for c in calls], [{}, {"query": "a"}, {"query": "b"}])

    def test_read_only_is_the_default(self):
        run("switch", "pyzotero", "--exe", self.exe)
        self.assertEqual([v["args"] for v in self.views("pyzotero")], [[], []])

    def test_hybrid_has_one_writer_in_both_clients(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.add_official()
        self.assertEqual(run("switch", "hybrid", "--official", "zotero"), 0)
        for view in self.views("zotero"):
            self.assertIn("zotero_add_items", view["deny"])
            self.assertNotIn("zotero_search", view["deny"])
        self.assertEqual(run("switch", "hybrid", "--writer", "official"), 0)
        self.assertEqual([v["args"] for v in self.views("pyzotero")], [[], []])
        for view in self.views("zotero"):
            self.assertEqual(view["deny"], ["zotero_merge_items"])
        self.assertEqual(run("switch", "pyzotero"), 0)
        self.assertEqual([v["active"] for v in self.views("zotero")], [False, False])

    def test_failed_switches_leave_the_working_mode(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        good = self.settings()
        self.assertEqual(run("switch", "hybrid"), 1)                       # no official server at all
        self.assertEqual(run("switch", "official", "--official", "zotero"), 1)
        self.add_official()
        good = self.settings()
        self.assertEqual(run("switch", "official", "--official", "zotero"), 1)  # no citation-key lookup
        self.assertEqual(self.settings(), good)
        with patch.object(env, "verify", side_effect=env.Problem("a client kept the old writer")):
            self.assertEqual(run("switch", "hybrid", "--official", "zotero"), 1)  # fails after writing
        self.assertEqual(self.settings(), good)
        self.assertEqual(env.read_json(env.state_dir() / "state.json")["mode"], "pyzotero")

    def test_official_only_when_it_covers_everything(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.add_official()
        covers = json.loads(json.dumps(env.PROVIDERS))
        covers["official"]["capabilities"]["citation-key"]["tool"] = "zotero_search"
        with patch.object(env, "PROVIDERS", covers):
            self.assertEqual(run("switch", "official", "--official", "zotero"), 0)
        self.assertEqual([v["active"] for v in self.views("pyzotero")], [False, False])
        self.assertEqual(run("rollback"), 0)
        self.assertEqual([v["active"] for v in self.views("pyzotero")], [True, True])

    def test_missing_program_or_old_version_changes_nothing(self):
        before = self.settings()
        self.assertEqual(run("switch", "pyzotero", "--exe", str(self.root / "bin/none")), 1)
        old = self.program("old", "--library", str(self.root / "library.json"), "--without", "find_by_citation_key")
        self.assertEqual(run("switch", "pyzotero", "--writes", "on", "--exe", old), 1)
        self.assertEqual(self.settings(), before)


class Looking(unittest.TestCase):
    def answers(self, api, release="10.0.0"):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200 if "ping" in self.path else api)
                self.send_header("X-Zotero-Version", release)
                self.end_headers()

            def do_POST(self):
                self.send_response(404)
                self.end_headers()

            def log_message(self, *_):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return env.zotero_status(f"http://127.0.0.1:{server.server_port}")

    def test_zotero_answers(self):
        self.assertEqual(self.answers(403)["local_access"], "off")
        self.assertEqual(self.answers(200)["local_access"], "on")
        self.assertFalse(self.answers(200, "9.0.4")["can_write_locally"])
        self.assertFalse(env.zotero_status("http://127.0.0.1:9")["running"])

    def test_a_blocked_check_is_not_reported_as_a_closed_zotero(self):
        blocked = env.urllib.error.URLError(PermissionError(1, "Operation not permitted"))
        with patch.object(env.urllib.request.OpenerDirector, "open", side_effect=blocked):
            self.assertEqual(env.zotero_status()["running"], "unknown")

    def test_a_plugin_that_is_switched_off_does_not_compete(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, {"CODEX_HOME": folder}):
            (Path(folder) / "plugins/cache/shop/zotero").mkdir(parents=True)
            self.assertEqual(env.skill_links()["codex"]["zotero_plugins"], ["shop/zotero"])
            (Path(folder) / "config.toml").write_text('[plugins."zotero@shop"]\nenabled = false\n')
            self.assertEqual(env.skill_links()["codex"]["zotero_plugins"], [])

    def test_unmarked_official_tool_counts_as_a_write(self):
        self.assertTrue(env.is_write("official", {"name": "zotero_new_thing"}))
        self.assertTrue(env.is_risky({"name": "zotero_delete_tags"}))
        self.assertFalse(env.is_risky({"name": "find_duplicates"}))

    def test_a_silent_server_is_reported(self):
        with self.assertRaises(env.Problem):
            env.list_tools([sys.executable, "-c", "import time; time.sleep(9)"], timeout=1)


if __name__ == "__main__":
    unittest.main()
