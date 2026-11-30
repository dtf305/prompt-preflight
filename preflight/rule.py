"""The canonical pre-flight rule text, and personalisation from a prompt profile.

One source of truth for the discipline the surfaces inject (Kiro steering, Cursor
rule, Codex AGENTS.md, the skill, the chat tools). `personalize()` tunes it to a
person's own weak spots — produced by the audit's style profiler — so the advice
is about how *they* actually prompt, not a generic checklist.
"""
from __future__ import annotations

from typing import Dict, List

# Agentic tools (browse a repo): reuse context + make the request correct.
BASE_RULE = """\
# Prompt pre-flight

Before exploring the codebase or editing, do one pre-flight step. Avoid two wastes:
acting on an underspecified request, and re-gathering context you already have.

- **Reuse what you have.** Before you read a file or run a search, check whether you
  already did it this session. If so, use what you already saw — do not re-read or
  re-search unless the file changed. If the request names a file, open the path you
  already know instead of searching for it.
- **Make the request correct, then confirm — don't guess, don't interrogate.** Check
  it names a target (a file, function or symbol), a goal (what should change), and a
  definition of done (a test to pass or a behaviour to produce). If any is vague or
  missing, state the specific task you are about to do in one line — target + change
  + how you will verify it — and proceed unless corrected. Ask an open question only
  when you genuinely cannot form a specific interpretation.
  - Example — request: "fix the auth bug". Say: "I'll make `login()` in `auth.py`
    reject an expired token with 401 instead of 500, verified by a new
    `test_expired_token` — proceeding unless you'd rather otherwise." Then go.
- **Then go straight to the known files.** Don't re-explore the repo to rediscover
  what you already have.

Keep it to one step — this saves re-work, it is not extra process."""

# Chat assistants (no repo): make the request correct, reuse the conversation.
CHAT_RULE = """\
Before you act on a task or coding request, do a quick pre-flight:

- Reuse what's already established in this conversation. Don't re-ask for or
  re-derive facts, decisions or code already given; build on them.
- Make the request correct, then confirm — don't guess, don't interrogate. Check it
  names a target (what specifically to change or produce), a goal (what should
  change), and a definition of done (how we'll know it's right — a test, an output, a
  behaviour). If any is vague or missing, state back in one line the specific thing
  you're about to do and proceed unless corrected; ask a question only if you truly
  can't form a specific interpretation.
  - Example — "fix the auth bug" -> "I'll make the login check reject an expired
    token with a 401 instead of a 500, and show a test that proves it — proceeding
    unless you'd rather otherwise."
- Then answer directly, without restating what we've already settled.

Keep this to a quick check, not extra process."""

# Weak-spot key -> an extra reminder line. Keys match the audit's style habits.
EMPHASIS: Dict[str, str] = {
    "acceptance": "End every task with how we'll know it's done — a test that passes or a specific "
                  "behaviour. (You often leave this out.)",
    "format": "Say the output shape you want — a diff, JSON, a table, one per line. (You rarely specify it.)",
    "constraint": "State the boundary — which files not to touch, what to keep unchanged, no new "
                  "dependencies. (You seldom set limits.)",
    "plan": "On a multi-step task, ask for a short plan first and confirm it before any code. (You rarely do.)",
    "example": "Give one concrete example when the format or the edge cases matter. (You rarely include one.)",
    "terse_followup": "When correcting, say what to change and why in the same line instead of 'no' / "
                      "'try again'. (Many of your prompts are short retries.)",
    "path": "Name the exact file or symbol up front. (You often don't.)",
}
_ORDER = ["path", "acceptance", "constraint", "format", "plan", "example", "terse_followup"]


def personalize(profile: Dict[str, bool], chat: bool = False) -> str:
    """Append a person-specific section for each weak spot flagged True in `profile`."""
    base = CHAT_RULE if chat else BASE_RULE
    weak = [k for k in _ORDER if profile.get(k)]
    if not weak:
        return base
    lines = ["", "", "## Tuned to your own prompt history",
             "You tend to skip these, and they are what make a request cheap to answer well:"]
    lines += [f"- {EMPHASIS[k]}" for k in weak]
    return base + "\n".join(lines)
