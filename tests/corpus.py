"""Labelled prompts for tuning and regression-testing the lint.

Each case: (prompt, has_goal, has_target, has_done). Labels reflect the intended
bar: a target is a named file/function/symbol (not "the handler"); a definition of
done is a test, an expectation, or a concrete behaviour/output (not "better" or
"faster"). Add real-world examples here as they come up.
"""

CASES = [
    # fully specified
    ("Fix the retry loop in `providers.py` so a 500 is retried and the test passes.", True, True, True),
    ("Add a --json flag to cli.py so it prints machine-readable output.", True, True, True),
    ("Refactor core.py to extract the lint into its own function; existing tests should still pass.", True, True, True),
    ("Implement rate limiting in security.py: return 429 after 60 requests per minute.", True, True, True),
    ("add tests for the csv_import module", True, True, True),
    ("investigate the flaky test in test_gateway.py and fix it", True, True, True),
    ("write a function parse_date() that returns a datetime", True, True, True),
    ("Change augment() in core.py to cap listed files at 40 so huge sessions don't bloat the context.",
     True, True, True),
    ("Update the README so the install steps match the new CLI flags.", True, True, True),

    # missing a definition of done (target + goal, no success criterion)
    ("rename TenantAuth to TenantGate across the repo", True, True, False),
    ("Document the --csv flag in RUN_PROVIDER_AUDIT.txt.", True, True, False),

    # missing a target
    ("Make the dashboard load faster.", True, False, False),
    ("optimize the query", True, False, False),
    ("clean up the imports", True, False, False),

    # vague / underspecified
    ("make it better", True, False, False),
    ("why is this slow?", False, False, False),
    ("help", False, False, False),
]
