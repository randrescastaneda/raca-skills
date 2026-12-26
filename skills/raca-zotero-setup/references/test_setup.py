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
                ("edit", {"key": "A1", "fields": {"title": "New", "date": "2020"}}, {"title": "Old", "date": None, "files": {}}),
                ("tag", {"key": "A1", "tags": ["y"]}, {"tags": [{"tag": "x"}]}),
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
        for job, arguments in (("edit", {"key": "A1", "fields": {"title": "New"}}), ("edit-note", {"key": "N1", "content": "mine"}),
                               ("untag", {"key": "A1", "tags": ["x"]})):
            self.pretend_group(faults=[{"tool": "update_item", "call": 1, "kind": "human-edit"}])
            code, report, _ = self.change("Libros", job, arguments)
            saved = {i["key"]: i for i in json.loads((self.root / "library.json").read_text())["items"]}
            self.assertEqual((code, saved["A1"]["title"], saved["N1"]["note"]), (1, "Old", "their words"), job)
            if job == "untag":
                self.assertEqual(saved["A1"]["tags"], ["x", "added by hand"])
            self.assertIn("mismatch", report["answer"]["error"])

    def test_a_group_change_shows_every_record_it_touches(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        code, report, _ = self.change("Libros", "relate", {"key": "A1", "link": ["N1"]})
        self.assertEqual((code, report["before"]), (0, {k: {"relations": None, "files": {}} for k in ("A1", "N1")}))
        code, _, calls = self.change("Libros", "relate", {"key": "A1", "unlink": ["GONE"]})
        self.assertEqual((code, set(calls)), (1, {"get_item"}))
        # Adding must not change a record that Pyzotero finds by its title.
        for job, arguments in (("import", {"data": "@article{x, title={Old}}", "tags": ["y"]}),
                               ("add-identifier", {"identifiers": ["10.1/x"], "tags": ["y"]})):
            self.assertEqual(self.change("Libros", job, {**arguments, "if_exists": "file"}), (1, None, []), job)
        self.assertEqual(self.change("Libros", "import", {"data": "@article{x, title={Old}}", "tags": ["y"]})[0], 0)
        self.assertEqual(json.loads((self.root / "library.json").read_text())["items"][0]["tags"], ["x"])

    def test_untag_takes_off_only_the_named_tags(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        record = {"key": "A1", "itemType": "book", "title": "Old", "tags": ["x", "X", "keep"], "collections": ["C1"]}
        real = env.list_tools
        for library, asked in (("Libros", ["--group", "13"]), ("personal", [])):
            self.pretend_group(items=[record])
            with patch.object(env, "list_tools", wraps=real) as made:
                code, report, calls = self.change(library, "untag", {"key": "A1", "tags": ["x"]})
            self.assertEqual((code, report["group"], calls), (0, library, ["get_item", "update_item", "get_item"]))
            self.assertEqual(report["before"], {"tags": [{"tag": "x"}, {"tag": "X"}, {"tag": "keep"}]})
            self.assertEqual([c.args[0][1:] for c in made.call_args_list], [asked, [*asked, "--enable-writes"], asked])
            saved = json.loads((self.root / "library.json").read_text())["items"][0]
            self.assertEqual((saved["tags"], saved["title"], saved["collections"]), (["X", "keep"], "Old", ["C1"]))
        # A tag that is not there, or no list of tags, changes nothing.
        for arguments, calls in (({"key": "A1", "tags": ["keep", "gone"]}, ["get_item"]), ({"key": "A1", "tags": []}, []),
                                 ({"key": "a1", "tags": ["keep"]}, ["get_item"]), ({"key": "A1", "tags": "keep"}, []), ({"tags": ["keep"]}, []),
                                 ({"key": "OTHER", "tags": ["keep"]}, ["get_item"])):
            self.assertEqual(self.change("personal", "untag", arguments), (1, None, calls), arguments)
        self.assertEqual(self.change("personal", "tag", {"key": "A1", "tags": ["y"]}), (1, None, []))

    def test_untag_keeps_the_kind_of_the_other_tags(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        tags = ["by hand", {"tag": "from the publisher", "type": 1}, {"tag": "gone", "type": 1}]
        self.pretend_group(items=[{"key": "A1", "itemType": "book", "title": "Old", "tags": tags}])
        code, report, _ = self.change("Libros", "untag", {"key": "A1", "tags": ["gone"]})
        self.assertEqual((code, report["before"]["tags"]), (0, [{"tag": "by hand"}, *tags[1:]]))
        self.assertNotIn("also_changed", report)
        self.assertEqual(json.loads((self.root / "library.json").read_text())["items"][0]["tags"], tags[:2])

    def test_a_change_shows_what_zotero_changed_besides(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        record = {"key": "A1", "itemType": "book", "title": "Old", "tags": ["x"], "extra": "DOI: 10.1/x\nmy line"}
        moved = {"A1": {"DOI": {"before": None, "now": "10.1/x"},
                        "extra": {"before": "DOI: 10.1/x\nmy line", "now": "my line"}}}
        for job, arguments in (("untag", {"key": "A1", "tags": ["x"]}), ("tag", {"key": "A1", "tags": ["y"]}),
                               ("edit", {"key": "A1", "fields": {"title": "New"}})):
            self.pretend_group(items=[record])
            code, report, _ = self.change("Libros", job, arguments)
            self.assertEqual((code, report.get("also_changed")), (0, moved), job)
        # If the look afterwards fails, nobody has seen the change: it is not a success.
        self.pretend_group(items=[record], faults=[{"tool": "get_item", "call": 2, "kind": "busy"}])
        code, report, _ = self.change("Libros", "tag", {"key": "A1", "tags": ["y"]})
        self.assertEqual((code, report["answer"]["tags"], report["not_confirmed"]), (1, ["x", "y"], ["A1"]))
        self.assertNotIn("nothing was changed", json.dumps(report))

    def test_a_failed_change_shows_what_differs_all_the_same(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        books = [{"key": k, "itemType": "book", "title": k, "tags": ["x"]} for k in ("A1", "A2")]
        # One side of a link was saved and the other was not.
        self.pretend_group(items=books, faults=[{"tool": "set_related", "call": 1, "kind": "half-done"}])
        code, report, _ = self.change("Libros", "relate", {"key": "A1", "link": ["A2"]})
        self.assertEqual((code, report["differs_now"]), (1, {"A1": {"relations": {"before": None, "now": ["A2"]}}}))
        # The answer was lost, but the change was made.
        self.pretend_group(items=books, faults=[{"tool": "add_tags", "call": 1, "kind": "lost-reply"}])
        code, report, _ = self.change("Libros", "tag", {"key": "A1", "tags": ["y"]})
        self.assertEqual((code, report["differs_now"]["A1"]["tags"]["now"]), (1, [{"tag": "x"}, {"tag": "y"}]))
        # Refused, and nothing differs.
        self.pretend_group(items=books, faults=[{"tool": "add_tags", "call": 1, "kind": "refused"}])
        code, report, _ = self.change("Libros", "tag", {"key": "A1", "tags": ["y"]})
        self.assertEqual((code, set(report)), (1, {"group", "before", "answer"}))
        # One record that cannot be read does not hide the other.
        self.pretend_group(items=books)
        records = {k: {"key": k, "title": "before"} for k in ("A1", "A2")}
        real = env.group_record
        with patch.object(env, "group_record", side_effect=lambda c, key, **how: real(c, key, **how) if key == "A1"
                          else (_ for _ in ()).throw(env.Problem("busy"))):
            found = env.look_again([self.exe], records, (), {})
        self.assertEqual((found["also_changed"]["A1"]["title"]["now"], found["not_confirmed"]), ("A1", ["A2"]))

    def test_a_list_of_groups_in_another_form_is_a_plain_problem(self):
        for body in ("[{}]", "7", "no", '[{"id": 1, "data": null}]', '[{"id": 1, "data": {"name": null}}]',
                     '[{"id": 1, "data": {"name": 5}}]'):
            with patch.object(env, "fetch", return_value=(200, {}, body)), self.assertRaises(env.Problem, msg=body):
                env.group_libraries()

    def test_files_that_cannot_be_read_do_not_stop_a_change(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        real = env.list_tools
        def silent(command, timeout=40, call=None):
            if call and call[0] == "get_children":
                if answer is None:
                    raise env.Problem("did not answer")
                return answer
            return real(command, timeout=timeout, call=call)
        for answer in (None, "", "{}", "[{}]", "null"):
            self.pretend_group()
            with patch.object(env, "list_tools", side_effect=silent):
                code, report, _ = self.change("Libros", "edit", {"key": "A1", "fields": {"title": "New"}})
            self.assertEqual((code, report["before"]), (0, {"title": "Old", "files": "could not be read"}), answer)

    def test_a_group_called_personal_is_never_mixed_up(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        with patch.dict(GROUPS, {"14": "Personal"}):
            for name in ("personal", "Personal"):
                self.assertEqual(self.change(name, "untag", {"key": "A1", "tags": ["x"]}), (1, None, []), name)
            self.assertEqual(self.change("14", "untag", {"key": "A1", "tags": ["x"]})[1]["group"], "Personal")

    def test_edit_in_a_group_takes_no_lists_and_no_trash(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        for fields in ({"deleted": True}, {"deleted": 1, "title": "New"}, {"tags": []}, {"collections": ["C1"]},
                       {"relations": {}}, {"key": "N1", "title": "New"}, {"version": 0, "title": "New"}):
            self.assertEqual(self.change("Libros", "edit", {"key": "A1", "fields": fields}), (1, None, []), fields)
            # The other jobs do not let them pass either.
            self.assertEqual(self.change("Libros", "edit-note", {"key": "N1", "content": "mine", "fields": fields}), (1, None, []))
        new = {"item_type": "book", "fields": {"title": "New", "deleted": True}}
        self.assertEqual(self.change("Libros", "create", new), (1, None, []))

    def test_an_edit_shows_the_files_that_zotero_may_rename(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        pdf = {"key": "F1", "itemType": "attachment", "parentItem": "A1", "title": "Old.pdf", "filename": "Old.pdf"}
        link = {"key": "F2", "itemType": "attachment", "parentItem": "A1", "title": "A web address"}
        self.pretend_group(items=[{"key": "A1", "itemType": "book", "title": "Old"}, pdf, link,
                                  {"key": "A2", "itemType": "book", "title": "Other"}])
        files = {"F1": {"title": "Old.pdf", "filename": "Old.pdf"}}
        _, report, _ = self.change("Libros", "relate", {"key": "A1", "link": ["A2"]})
        self.assertEqual([report["before"][k]["files"] for k in ("A1", "A2")], [files, {}])
        code, report, _ = self.change("Libros", "edit", {"key": "A1", "fields": {"title": "New"}})
        self.assertEqual((code, report["before"]), (0, {"title": "Old", "files": files}))
        # A file is not a record with files of its own.
        self.assertEqual(self.change("Libros", "edit", {"key": "F1", "fields": {"title": "Mine"}})[2],
                         ["get_item", "update_item", "get_item"])

    def test_item_fields_says_where_to_ask(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        for command in ("group", "group-change"):
            shown = io.StringIO()
            with patch.object(env, "group_libraries", return_value=GROUPS), patch.object(sys, "stderr", shown), \
                    patch.object(sys, "argv", ["x", command, "Libros", "item-fields", '{"item_type": "book"}', "--exe", self.exe]):
                self.assertEqual(env.main(), 1)
            self.assertIn("the same for every library", shown.getvalue(), command)
        self.assertEqual(run("call", "codex", "pyzotero", "item-fields", '{"item_type": "book"}'), 0)
        run("switch", "pyzotero", "--writes", "off", "--exe", self.exe)
        with patch.object(sys, "stderr", io.StringIO()) as shown, \
                patch.object(sys, "argv", ["x", "group-change", "Libros", "item-fields", "{}", "--exe", self.exe]):
            self.assertEqual(env.main(), 1)
        self.assertIn("only while changes are allowed", shown.getvalue())

    def test_a_new_record_in_a_group_is_always_new(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        copied = {"key": "A1", "version": 0, "title": "New", "tags": [{"tag": "private"}]}
        # With the type in both places, Pyzotero would save one and announce the other.
        for fields in (copied, {"title": "New", "itemType": "report"}, {"title": "New", "creators": []}):
            self.assertEqual(self.change("Libros", "create", {"item_type": "book", "fields": fields}), (1, None, []))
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
        self.assertEqual(self.change("Libros", "edit-note", {"key": "A1", "content": "x"}), (1, None, ["get_item"]))
        for kind in ("outer-error", "plain-text", "empty", "null", "list", "nothing"):
            # The change was made and the answer does not say so. The old and the new values are shown.
            self.pretend_group(faults=[{"tool": "add_tags", "call": 1, "kind": kind}])
            code, report, _ = self.change("Libros", "tag", {"key": "A1", "tags": ["y"]})
            self.assertEqual((code, report["before"], report["differs_now"]["A1"]["tags"]["now"]),
                             (1, {"tags": [{"tag": "x"}]}, [{"tag": "x"}, {"tag": "y"}]), kind)
            self.pretend_group(faults=[{"tool": "add_tags", "call": 1, "kind": kind}])
            (self.root / "library.json.calls").write_text("")
            self.assertEqual(run("call", "codex", "pyzotero", "tag", '{"key": "A1", "tags": ["y"]}'), 1, kind)

    def test_arguments_that_do_not_fit_are_never_sent(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        for job, arguments in (
                # Pyzotero turns text into an object or a flag, so it would do what the checks did not see.
                ("create", {"item_type": "book", "fields": '{"title": "New", "deleted": true}'}),
                ("edit", {"key": "A1", "fields": '{"deleted": true}'}), ("edit", {"key": "A1", "fields": ["title"]}),
                ("edit-note", {"key": "N1", "content": "a < b", "is_html": "false"}),
                # The script would look at one record while Pyzotero changes the other.
                ("file", {"key": "A1", "item_key": "N1", "collection_key": "C1"}),
                ("edit", {"key": "A1"}), ("edit", {"key": "A1", "fields": {}}), ("edit", {"key": 1, "fields": {"title": "New"}}),
                ("edit-note", {"key": "N1"}), ("tag", {"key": "", "tags": ["y"]}), ("tag", {"key": "A1", "tags": [1]}),
                ("relate", {"key": "A1", "link": 1}), ("relate", {"key": "A1", "link": "N1"}),
                ("create", {"item_type": "book", "creators": ["Ann Lee"]}), ("new-collection", {"name": ["Methods"]}),
                ("import", {"data": "@article{x, title={New}}", "if_exist": "skip"}), ("import", {"format": "bibtex"}),
                ("import", {"data": "@article{x, title={New}}", "file_path": "/x.bib"})):
            self.assertEqual(self.change("Libros", job, arguments), (1, None, []), (job, arguments))
        # An optional argument may be null, and an empty note is a choice.
        self.assertEqual(self.change("Libros", "edit-note", {"key": "N1", "content": "", "is_html": None})[0], 0)

    def test_a_change_needs_the_exact_record(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        for arguments in ({"key": "A1", "link": ["n1"]}, {"key": "a1", "link": ["A1"]}, {"key": "A1", "unlink": ["n1"]}):
            code, report, calls = self.change("Libros", "relate", arguments)
            self.assertEqual((code, report, set(calls)), (1, None, {"get_item"}), arguments)
        # A server that answers about another record, or in a form of its own.
        for answer in ({"key": "B2", "data": {"tags": []}}, {"key": "A1", "data": None}, {"key": "A1"},
                       {"key": "A1", "data": {"key": "B2", "tags": []}}, [], None, "", "no"):
            with patch.object(env, "list_tools", return_value=json.dumps(answer)), self.assertRaises(env.Problem) as stopped:
                env.group_record([self.exe], "A1")
            self.assertIn("nothing was changed", str(stopped.exception), answer)
        self.pretend_group(faults=[{"tool": "get_item", "call": 1, "kind": "refused"}])
        shown = io.StringIO()
        with patch.object(sys, "stderr", shown), self.assertRaises(env.Problem) as stopped:
            (self.root / "library.json.calls").write_text("")
            env.group_record([self.exe], "A1")
        self.assertIn("Daily limit", str(stopped.exception))

        for data in ({}, {"tags": ["x"], "version": 1}, {"tags": [{}], "version": 1}):
            with patch.object(env, "list_tools", return_value=json.dumps({"key": "A1", "data": data})) as made:
                self.assertEqual(self.change("Libros", "untag", {"key": "A1", "tags": ["x"]})[:2], (1, None), data)
            self.assertEqual(made.call_count, 1)

    def test_a_value_that_zotero_drops_is_never_a_success(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        book = {"key": "A1", "itemType": "book", "title": "Old", "accessDate": "2024-01-02", "tags": ["x"]}
        for fields, now in (({"accessDate": "12/15/2025"}, ""), ({"accessDate": "-"}, ""), ({"note": "mine"}, None),
                            ({"parentItem": "A1"}, None)):
            self.pretend_group(items=[book])
            code, report, _ = self.change("Libros", "edit", {"key": "A1", "fields": {**fields, "title": "New"}})
            (name, sent), = fields.items()
            self.assertEqual((code, report["not_as_sent"]), (1, {"A1": {name: {"sent": sent, "now": now}}}))
            self.assertEqual(report["before"][name], book.get(name))
        self.pretend_group(items=[book])
        new = {"item_type": "book", "fields": {"title": "New", "accessDate": "15.12.2025"},
               "creators": [{"creatorType": "author", "firstName": "", "lastName": "Lee"}]}
        code, report, calls = self.change("Libros", "create", new)
        self.assertEqual((code, list(report["not_as_sent"].values()), calls),
                         (1, [{"accessDate": {"sent": "15.12.2025", "now": ""}}], ["create_item", "get_item"]))
        # Nobody saw the new record, or the lost value.
        for tool, job, arguments in (("create_item", "create", new), ("update_item", "edit", {"key": "A1", "fields": {"accessDate": "no"}})):
            self.pretend_group(items=[book], faults=[{"tool": "get_item", "call": 1 if job == "create" else 2, "kind": "busy"}])
            code, report, _ = self.change("Libros", job, arguments)
            self.assertEqual((code, len(report["not_confirmed"]), "not_as_sent" in report), (1, 1, False), job)
        # Zotero writes these in its own way, and nothing is lost.
        for field, sent, saved in (
                ("title", " New ", "New"), ("title", "a\nb", "a b"), ("title", "e\u0301", "\u00e9"), ("volume", 5, "5"),
                ("volume", 0, "0"), ("date", "", None), ("parentItem", False, None), ("creators", [], None),
                ("ISBN", "9780306406157", "978-0-306-40615-7"),
                ("creators", [{"lastName": "Mu\u0301"}], [{"lastName": "M\u00fa", "firstName": ""}]),
                ("tags", [{"tag": "b"}, {"tag": "a", "type": 0}], [{"tag": "a"}, {"tag": "b"}]),
                ("tags", [{"tag": "b", "type": 1}], [{"type": 1, "tag": "b"}])):
            self.assertEqual(env.plain(field, sent), env.plain(field, saved), sent)
        # Everything else is shown: the script cannot know whether something was lost.
        for field, sent, saved in (
                ("title", "New", "Old"), ("title", "New", None), ("title", "", "Old"), ("title", "re-form", "reform"),
                ("accessDate", "---", ""), ("date", "2025-12-15 (online)", "(online)"), ("volume", 0, ""),
                ("ISBN", "9780306406157/9780140328721", "978-0-306-40615-7"),
                ("creators", [{"creatorType": "editor", "name": "Lee"}], [{"creatorType": "author", "name": "Lee"}]),
                ("creators", [{"name": "Lee"}, {"name": "Osei"}], [{"name": "Osei"}, {"name": "Lee"}]),
                ("tags", [{"tag": "b"}], []), ("tags", [{"tag": "b"}], "b"), ("tags", [{"tag": "b", "type": 1}], [{"tag": "b"}])):
            self.assertNotEqual(env.plain(field, sent), env.plain(field, saved), sent)

    def test_a_new_parent_is_shown_too(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        note = {"key": "N1", "itemType": "note", "note": "x", "collections": ["C1"]}
        self.pretend_group(items=[{"key": "A1", "itemType": "book", "title": "Old", "collections": []}, note])
        code, report, _ = self.change("Libros", "edit", {"key": "N1", "fields": {"parentItem": "A1"}})
        self.assertEqual((code, report["before"]), (0, {"parentItem": None, "collections": ["C1"], "parent": {"A1": {"collections": []}}}))
        self.assertEqual(report["also_changed"], {"N1": {"collections": {"before": ["C1"], "now": []}},
                                                  "A1": {"collections": {"before": [], "now": ["C1"]}}})
        # Without a parent that can be read, nothing is sent.
        for parent in ("GONE", "a1", 5):
            self.assertEqual(self.change("Libros", "edit", {"key": "N1", "fields": {"parentItem": parent}}),
                             (1, None, ["get_item", "get_item"]), parent)

    def test_a_link_is_made_and_taken_off_on_both_sides(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group()
        for how, now in (("link", (["N1"], ["A1"])), ("link", (["N1"], ["A1"])), ("unlink", ([], []))):
            self.assertEqual(self.change("Libros", "relate", {"key": "A1", how: ["N1"]})[0], 0)
            saved = {i["key"]: i for i in json.loads((self.root / "library.json").read_text())["items"]}
            self.assertEqual((saved["A1"]["relations"], saved["N1"]["relations"]), now)

    def test_a_collection_beyond_the_first_hundred_is_found(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group(collections=[{"key": f"C{n}", "name": f"Name {n}"} for n in range(1300)])
        for n in (129, 1299):
            _, report, _ = self.change("Libros", "edit-collection", {"key": f"C{n}", "name": "New"})
            self.assertEqual(report["before"], {"name": f"Name {n}", "parent": None})

    def test_a_server_that_answers_nonsense_is_a_plain_problem(self):
        for reply in ('[]', '{"id": 1}', '{"id": 1, "result": null}', '{"id": 1, "result": {}}\n{"id": 2, "result": {"content": null}}',
                      '{"id": 1, "result": {}}\n{"id": 2, "result": {"content": ["x"]}}', '7\nnull'):
            with self.assertRaises(env.Problem, msg=reply):
                env.list_tools([sys.executable, "-c", f"print({reply!r}, flush=True); import time; time.sleep(1)"],
                               timeout=3, call=("get_item", {}))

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
        self.assertEqual(self.change("Libros", "tag", edit)[2], ["get_item", "add_tags", "get_item"])

    def test_a_group_change_respects_reading_only(self):
        run("switch", "pyzotero", "--exe", self.exe)
        self.pretend_group()
        self.assertEqual(self.change("Libros", "tag", {"key": "A1", "tags": ["y"]}), (1, None, []))

    def test_a_lost_answer_keeps_the_old_values(self):
        run("switch", "pyzotero", "--writes", "on", "--exe", self.exe)
        self.pretend_group(faults=[{"tool": "add_tags", "call": 1, "kind": "lost-reply"}])
        code, report, _ = self.change("Libros", "tag", {"key": "A1", "tags": ["y"]})
        self.assertEqual((code, report["before"]), (1, {"tags": [{"tag": "x"}]}))
        real = env.list_tools
        with patch.object(env, "list_tools", side_effect=lambda command, **how: real(command, **how)
                          if "--enable-writes" not in command else (_ for _ in ()).throw(env.Problem("no answer"))):
            code, report, _ = self.change("Libros", "tag", {"key": "A1", "tags": ["z"]})
        self.assertEqual((code, report["before"]), (1, {"tags": [{"tag": "x"}, {"tag": "y"}]}))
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
