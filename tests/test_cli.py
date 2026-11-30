"""The --self-check output is a deterministic proof the engine runs."""
import unittest

from preflight.cli import self_check


class TestSelfCheck(unittest.TestCase):
    def test_output_shows_reuse_and_silent_cases(self):
        out = self_check()
        # reuse block appears for the two cases that have a manifest
        self.assertEqual(out.count("REUSE it"), 2)
        self.assertIn("app/server.py", out)
        self.assertIn("TenantAuth", out)
        # the vague case flags a missing target
        self.assertIn("no target named", out)
        # the complete, fresh-session case injects nothing
        self.assertIn("(nothing — request is complete and no context to reuse)", out)

    def test_deterministic(self):
        self.assertEqual(self_check(), self_check())


if __name__ == "__main__":
    unittest.main()
