"""The canonical rule, personalisation, and that the surface files stay in sync."""
import os
import unittest

from preflight.rule import BASE_RULE, CHAT_RULE, EMPHASIS, personalize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestPersonalize(unittest.TestCase):
    def test_empty_profile_is_base(self):
        self.assertEqual(personalize({}), BASE_RULE)
        self.assertEqual(personalize({"acceptance": False}), BASE_RULE)

    def test_weak_spots_appended_in_order(self):
        out = personalize({"terse_followup": True, "acceptance": True, "path": True})
        self.assertIn("Tuned to your own prompt history", out)
        # ordered: path before acceptance before terse_followup
        i_path = out.index(EMPHASIS["path"])
        i_acc = out.index(EMPHASIS["acceptance"])
        i_terse = out.index(EMPHASIS["terse_followup"])
        self.assertLess(i_path, i_acc)
        self.assertLess(i_acc, i_terse)
        self.assertTrue(out.startswith(BASE_RULE))

    def test_chat_variant(self):
        out = personalize({"format": True}, chat=True)
        self.assertTrue(out.startswith(CHAT_RULE))
        self.assertIn(EMPHASIS["format"], out)


class TestSurfacesInSync(unittest.TestCase):
    def _body(self, path):
        with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
            return fh.read()

    def test_kiro_steering_contains_base_rule(self):
        self.assertIn(BASE_RULE, self._body("kiro/steering.md"))

    def test_cursor_rule_contains_base_rule(self):
        self.assertIn(BASE_RULE, self._body("integrations/cursor/prompt-preflight.mdc"))

    def test_codex_agents_contains_base_rule(self):
        self.assertIn(BASE_RULE, self._body("integrations/codex/AGENTS.md"))

    def test_chat_files_contain_chat_rule(self):
        self.assertIn(CHAT_RULE, self._body("integrations/chatgpt/custom-instructions.md"))
        self.assertIn(CHAT_RULE, self._body("integrations/grok/custom-instructions.md"))


if __name__ == "__main__":
    unittest.main()
