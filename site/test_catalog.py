"""Exercise discovery and rendering without modifying the real catalog."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build


class CatalogTest(unittest.TestCase):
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

    @patch("sys.argv", ["build.py"])
    def test_new_skill_needs_no_registration(self):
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
            page = (dist / "skills/raca-demo/index.html").read_text()
            self.assertIn('href="#example-1"', page)
            self.assertIn('id="example-1"', page)
            self.assertIn("Check x &lt; 3", page)
            self.assertNotIn("Internal skill instructions", page)
            self.assertFalse((dist / "skills/raca-demo/SKILL.md").exists())


if __name__ == "__main__":
    unittest.main()
