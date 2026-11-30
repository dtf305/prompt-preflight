#!/usr/bin/env python3
"""Claude Code UserPromptSubmit hook: inject pre-flight context before the agent runs.

Claude Code calls this with a JSON event on stdin that includes the user's prompt,
the transcript path, and the cwd. We build a manifest of what the session already
has (files read, searches run), lint the prompt, and return context to inject via
`hookSpecificOutput.additionalContext`. We never block and never print the prompt.

Wire it in .claude/settings.json:

    {
      "hooks": {
        "UserPromptSubmit": [
          { "hooks": [ { "type": "command",
              "command": "python3 /ABS/PATH/prompt-preflight/hooks/claude_code_user_prompt_submit.py" } ] }
        ]
      }
    }
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from preflight.core import augment            # noqa: E402
from preflight.transcript import from_claude_code_transcript, Manifest  # noqa: E402


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0  # never break the turn
    prompt = event.get("prompt") or ""
    transcript = event.get("transcript_path") or ""
    cwd = event.get("cwd") or event.get("workspace") or os.getcwd()

    manifest = from_claude_code_transcript(transcript) if transcript else Manifest()
    res = augment(prompt, manifest, cwd)
    if not res.added:
        return 0
    out = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                  "additionalContext": res.context}}
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # noqa: BLE001 — a hook must never crash the session
        sys.exit(0)
