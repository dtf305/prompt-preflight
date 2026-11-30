# Contributing

Thanks for helping make prompt-preflight better. It stays small and dependency-free
on purpose.

## Ground rules

- **Standard library only.** No third-party packages. It must run on Python 3.9+.
- **No network, no stored prompt text.** The engine reads structure (tool names, file
  paths, search patterns) and discards prompt text. Keep it that way.
- **One source of truth for the rule.** The rule text lives in `preflight/rule.py`
  (`BASE_RULE` / `CHAT_RULE` / `EMPHASIS`). Do not hand-edit the surface files
  (`kiro/steering.md`, `integrations/*/`, chat files): change `rule.py`, then
  regenerate them. A test checks they stay in sync.
- **No em-dashes.** House style. A hyphen or a period instead.

## Dev loop

```
python3 -m unittest discover -s tests -q     # run the tests
python3 preflight/cli.py --self-check         # see the engine output
```

## Good ways to help

- **Add corpus cases** (`tests/corpus.py`): real vague vs. complete prompts, each
  labelled `(has_goal, has_target, has_done)`. Run the suite; if the lint disagrees
  with a label, either the label is wrong or a matcher in `preflight/core.py` needs a
  tweak. This is the highest-value, lowest-risk contribution. Label: `corpus`.
- **Add or fix a tool integration** (`integrations/`, `kiro/`, `hooks/`): a new
  surface, or a correction to a path/front-matter for a tool version. Include where
  the file goes and a one-line test. Label: `integration`.
- **Improve the rule wording** (`preflight/rule.py`): changes here flow to every
  surface. Keep it short and actionable. Label: `rule-wording`.
- **Docs**: clearer setup, a tool we missed. Label: `docs`.

## Branches and releases

- `main` is where PRs merge (development).
- `stable` is what installs track by default; maintainers merge `main -> stable` to
  release. So a merged PR reaches users when it is promoted to `stable`.

## Pull requests

1. Branch off `main`.
2. Make the change; if it touches the rule, edit `rule.py` and regenerate the
   surfaces.
3. `python3 -m unittest discover -s tests -q` must pass (and add a test for new
   behaviour).
4. Open the PR against `main` with a short description and, if it is a rule change,
   the before/after wording.
