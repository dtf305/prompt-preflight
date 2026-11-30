"""Regression: the lint must match the labelled corpus exactly."""
import unittest

from preflight.core import lint_prompt
from tests.corpus import CASES


class TestCorpus(unittest.TestCase):
    def test_every_case_matches_its_label(self):
        wrong = []
        for prompt, g, t, d in CASES:
            lint = lint_prompt(prompt)
            if (lint.has_goal, lint.has_target, lint.has_done) != (g, t, d):
                wrong.append((prompt, (g, t, d), (lint.has_goal, lint.has_target, lint.has_done)))
        self.assertEqual(wrong, [], f"{len(wrong)} lint mismatches: {wrong}")


if __name__ == "__main__":
    unittest.main()
