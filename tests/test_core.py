import json
import os
import tempfile
import unittest

from preflight.core import augment, lint_prompt
from preflight.transcript import Manifest, from_records, from_claude_code_transcript


class TestLint(unittest.TestCase):
    def test_complete_prompt_has_no_gaps(self):
        lint = lint_prompt("Fix the retry loop in `providers.py` so that a 500 is retried "
                           "and the test passes.")
        self.assertTrue(lint.has_goal and lint.has_target and lint.has_done)
        self.assertEqual(lint.gaps, [])

    def test_vague_prompt_flags_every_gap(self):
        lint = lint_prompt("make it better")
        self.assertFalse(lint.has_target)
        self.assertFalse(lint.has_done)
        self.assertEqual(len(lint.gaps), 2)  # has a verb ("make"), missing target + done

    def test_empty_prompt(self):
        self.assertEqual(len(lint_prompt("").gaps), 3)


class TestManifest(unittest.TestCase):
    def test_from_records_classifies_and_dedupes(self):
        m = from_records([
            {"tool": "Read", "input": {"file_path": "a.py"}},
            {"tool": "Read", "input": {"file_path": "a.py"}},      # dup
            {"tool": "Grep", "input": {"pattern": "def foo"}},
            {"tool": "Edit", "input": {"file_path": "b.py"}},
            {"tool": "mcp__x__read_file", "input": {"path": "c.py"}},
            {"tool": "codebase_search", "input": {"query": "auth flow"}},
        ])
        self.assertEqual(m.files_read, ["a.py", "c.py"])
        self.assertEqual(m.files_edited, ["b.py"])
        self.assertEqual(m.searches, ["def foo", "auth flow"])

    def test_claude_code_transcript(self):
        lines = [
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "ok"},
                {"type": "tool_use", "name": "Read", "input": {"file_path": "x.py"}}]}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Glob", "input": {"pattern": "**/*.ts"}}]}},
        ]
        fh = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
        for ln in lines:
            fh.write(json.dumps(ln) + "\n")
        fh.close()
        m = from_claude_code_transcript(fh.name)
        self.assertEqual(m.files_read, ["x.py"])
        self.assertEqual(m.searches, ["**/*.ts"])
        os.unlink(fh.name)


class TestAugment(unittest.TestCase):
    def test_injects_reuse_block(self):
        m = Manifest(files_read=["app/server.py", "app/db.py"], searches=["TenantAuth"])
        res = augment("add a health endpoint to server.py", m)
        self.assertTrue(res.added)
        self.assertIn("REUSE", res.context)
        self.assertIn("app/server.py", res.context)
        self.assertIn("TenantAuth", res.context)
        self.assertEqual(res.reused_reads, 2)

    def test_resolves_named_file_to_repo_path(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "pkg"))
        open(os.path.join(d, "pkg", "widget.py"), "w").close()
        res = augment("refactor widget.py to add caching", Manifest(), d)
        self.assertTrue(any("widget.py -> " in r for r in res.resolved))
        self.assertIn("pkg/widget.py", res.context)

    def test_silent_when_nothing_to_add(self):
        # complete prompt, empty manifest, no repo: no reuse block, no gaps, no resolve
        res = augment("Fix the retry in `providers.py` so the test passes.", Manifest(), "")
        self.assertFalse(res.added)
        self.assertEqual(res.context, "")

    def test_flags_gaps_for_vague_prompt(self):
        res = augment("make it faster", Manifest(), "")
        self.assertIn("Prompt check", res.context)


if __name__ == "__main__":
    unittest.main()
