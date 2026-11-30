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

    # --- grown corpus: more real-world cases ---
    # complete
    ("Add a --verbose flag to main.py that prints each step to stderr; existing tests must pass.",
     True, True, True),
    ("Refactor UserService to split out the email sending into a Notifier class, keeping behaviour "
     "unchanged and the tests green.", True, True, True),
    ("Cap the upload size in handlers/upload.py to 10MB and return 413 above it; test_upload covers it.",
     True, True, True),
    ("Document the new --csv flag in README so users know it needs a Console export.", True, True, False),
    ("Speed up load_config() in config.py so it doesn't re-read the file on every call; tests still pass.",
     True, True, True),

    # missing a definition of done (has target + goal)
    ("Move the parsing helpers out of app.py into parsers.py", True, True, False),
    ("Convert db.py from sqlite to postgres", True, True, False),
    ("Delete the legacy v1 endpoints in routes.py", True, True, False),

    # missing a target (has goal, maybe done)
    ("Improve error handling so failures return a clear message", True, False, True),
    ("Speed up the build", True, False, False),
    ("Add logging", True, False, False),

    # vague
    ("this is broken", False, False, False),
    ("continue", False, False, False),
    ("do the needful", False, False, False),
]
