"""Exercise discovery and rendering without modifying the real catalog."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build


class CatalogTest(unittest.TestCase):
    def test_only_the_opening_command_has_agent_syntax(self):
        for prefix in ("/", "$", ""):
            markup = build.command(prefix + "raca-demo notes/raca-demo", slug="raca-demo")
            self.assertEqual(markup.count('data-invoke="raca-demo"'), 1)
            self.assertIn(">/raca-demo</span> notes/raca-demo", markup)
        self.assertNotIn("data-invoke", build.command("deeper on 2"))
        self.assertNotIn("data-invoke", build.command("bash install.sh"))

    def test_sample_tables_escape_guide_content(self):
        markup = build.reply("| A | B |\n| 2 | <script> |")
        self.assertIn("<th>A</th>", markup)
        self.assertIn("<td>&lt;script&gt;</td>", markup)

    def test_only_untracked_review_copies_with_originals_are_skipped(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "skills" / "raca-demo"
            refs = folder / "references"
            refs.mkdir(parents=True)
            original = refs / "notes.md"
            copy = refs / "notes-reviewed.md"
            original.write_text("Original")
            with patch.object(build, "ROOT", root):
                baseline = build.source_revision(folder)
                copy.write_text("Comparison")
                # Without Git confirmation, the copy still counts.
                self.assertNotEqual(build.source_revision(folder), baseline)
                subprocess.run(["git", "init", "-q"], cwd=root, check=True)
                self.assertEqual(build.source_revision(folder), baseline)
                original.write_text("Edited")
                self.assertNotEqual(build.source_revision(folder), baseline)
                original.write_text("Original")
                unmatched = refs / "other-reviewed.md"
                unmatched.write_text("No original")
                self.assertNotEqual(build.source_revision(folder), baseline)
                unmatched.unlink()
                subprocess.run(["git", "add", str(copy)], cwd=root, check=True)
                self.assertNotEqual(build.source_revision(folder), baseline)

    def test_versions_follow_releases_and_detect_pending_edits(self):
        with TemporaryDirectory() as tmp, patch.object(build, "ROOT", Path(tmp)):
            def git(*args):
                subprocess.run(["git", *args], cwd=tmp, check=True, capture_output=True)

            guide = {"slug": "raca-demo", "sourceRevision": "12345678abcd"}
            path = Path(tmp) / "skills" / guide["slug"] / build.GUIDE
            path.parent.mkdir(parents=True)
            path.write_text("first")
            self.assertIsNone(build.collection_version())
            self.assertEqual(build.skill_version(guide, None), "Revision 12345678")
            git("init", "-q")
            git("add", "skills")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "test")
            for tag in ("v1.9.0", "v1.10.0", "v2.0.0-rc1", "demo"):
                git("tag", tag)
            release = build.collection_version()
            self.assertEqual(release, "v1.10.0")
            self.assertEqual(build.skill_version(guide, release), release)
            path.write_text("edited")
            self.assertEqual(build.skill_version(guide, release), "Unreleased")
            guide["slug"] = "raca-new"
            self.assertEqual(build.skill_version(guide, release), "Unreleased")

    def test_scenarios_are_linked_and_use_the_common_agents(self):
        guides = {s: {"slug": s, "title": s, "version": "v1.0.0", "sourceRevision": "12345678"}
                  for s in ("raca-one", "raca-two")}
        guides["raca-two"]["agents"] = ["claude"]
        case = {"slug": "one", "title": "A & B", "summary": "Sample", "topic": "Field",
                "setup": "A < B", "outcome": "Done",
                "steps": [{"skill": s, "title": "Step", "text": "Body", "prompt": "Check x < 3"}
                          for s in guides]}
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "cases.json"

            def read(*items):
                path.write_text(json.dumps(items))
                return build.read_scenarios(path, guides)

            case["steps"][0].update(sample="|Input|Output|\n|<a>|b|", followup="review one")
            cases = read(case)
            markup = build.scenario_page(cases[0], guides, cases)
            self.assertIn('data-agents="claude"', markup)
            self.assertEqual(markup.count('data-invoke="raca-one"'), 2)
            self.assertIn("review one", markup)
            self.assertIn("<td>&lt;a&gt;</td>", markup)
            self.assertIn("Worked example", markup)
            self.assertEqual(markup.count('<details class="try-step" open>'), len(case["steps"]))
            self.assertIn("<summary>Prompts</summary>", markup)
            self.assertIn("<summary>Prompt</summary>", markup)
            self.assertIn('href="../../skills/raca-two/"', markup)
            self.assertIn("Check x &lt; 3", markup)
            self.assertIn("A &amp; B", build.scenarios_page(cases, guides))
            self.assertIn('one/#step-2', build.scenario_links(guides["raca-two"], cases))
            with self.assertRaisesRegex(ValueError, "duplicate"):
                read(case, case)
            with self.assertRaisesRegex(ValueError, "two skills"):
                read(dict(case, steps=case["steps"][:1]))
            with self.assertRaisesRegex(ValueError, "public scenarios"):
                read(dict(case, setup="/home/example/private"))
            guides["raca-one"]["agents"] = ["codex"]
            with self.assertRaisesRegex(ValueError, "common agent"):
                read(case)
            del guides["raca-one"]
            with self.assertRaisesRegex(ValueError, "unknown skill"):
                read(case)

    @patch("sys.argv", ["build.py"])
    @patch.object(build, "read_scenarios", return_value=[])
    def test_new_skill_needs_no_registration(self, _cases):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "skills" / "raca-demo"
            guide = folder / build.GUIDE
            guide.parent.mkdir(parents=True)
            (folder / "SKILL.md").write_text("Internal skill instructions")
            guide.write_text(json.dumps({
                "title": "A new skill", "category": "Research & data",
                "summary": "Demo", "intro": "Overview", "activation": "Ask for a demo.",
                "options": {"demo": "Run a demo"},
                "examples": [{"title": "Try it", "prompt": "Check x < 3",
                              "result": "Done", "covers": ["demo"]}],
                "sourceRevision": build.source_revision(folder),
            }))
            dist = root / "dist"
            with patch.multiple(build, SKILLS=folder.parent, DIST=dist):
                self.assertEqual(build.main(), 0)
            home = (dist / "index.html").read_text()
            self.assertIn('data-filter="Research &amp; data"', home)
            self.assertIn('href="skills/raca-demo/"', home)
            self.assertIn("1 example", home)
            for name in ("site.js", "style.css"):
                asset = build.asset_name(name)
                self.assertNotEqual(asset, name)
                self.assertIn(f"./assets/{asset}", home)
                self.assertEqual((dist / "assets" / asset).read_bytes(),
                                 (build.SITE / "assets" / name).read_bytes())
            page = (dist / "skills/raca-demo/index.html").read_text()
            self.assertIn('aria-label="Coding agent"', page)
            self.assertIn('data-invoke="raca-demo"', page)
            self.assertIn('href="#example-1"', page)
            self.assertIn('id="example-1"', page)
            self.assertIn("Check x &lt; 3", page)
            self.assertNotIn("Internal skill instructions", page)
            self.assertFalse((dist / "skills/raca-demo/SKILL.md").exists())


if __name__ == "__main__":
    unittest.main()
