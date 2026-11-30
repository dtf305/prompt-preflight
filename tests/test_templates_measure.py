"""Templates (#2) and the re-lookup measurement (#5)."""
import unittest

from preflight.measure import measure_records
from preflight.templates import TEMPLATES, ORDER, get, listing


class TestTemplates(unittest.TestCase):
    def test_every_template_is_preflight_complete(self):
        # each skeleton should carry a target, a goal, and a done marker
        for name, body in TEMPLATES.items():
            low = body.lower()
            self.assertIn("<", body, name)                       # has a fill-in slot
            self.assertTrue("done when" in low or name in ("debug", "review"), name)

    def test_order_matches_keys(self):
        self.assertEqual(set(ORDER), set(TEMPLATES))

    def test_get_and_listing(self):
        self.assertTrue(get("bugfix").startswith("Fix "))
        self.assertEqual(get("nope"), "")
        self.assertIn("bugfix", listing())


class TestMeasure(unittest.TestCase):
    def test_counts_redundant_reads_and_repeated_searches(self):
        recs = [
            {"tool": "Read", "input": {"file_path": "a.py"}},
            {"tool": "Grep", "input": {"pattern": "x"}},
            {"tool": "Read", "input": {"file_path": "a.py"}},   # re-read
            {"tool": "Read", "input": {"file_path": "b.py"}},
            {"tool": "Read", "input": {"file_path": "a.py"}},   # re-read
            {"tool": "Grep", "input": {"pattern": "x"}},         # repeat
        ]
        m = measure_records(recs)
        self.assertEqual(m.total_reads, 4)
        self.assertEqual(m.unique_files, 2)
        self.assertEqual(m.redundant_reads, 2)
        self.assertEqual(m.files_multi, {"a.py": 3})
        self.assertEqual(m.repeated_searches, 1)
        self.assertEqual(m.searches_multi, {"x": 2})
        self.assertEqual(m.est_tokens(1000), 2000)

    def test_no_waste_is_zero(self):
        m = measure_records([{"tool": "Read", "input": {"file_path": "a.py"}}])
        self.assertEqual(m.redundant_reads, 0)
        self.assertEqual(m.files_multi, {})


if __name__ == "__main__":
    unittest.main()
