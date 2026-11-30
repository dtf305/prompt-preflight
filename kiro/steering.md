---
inclusion: always
---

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

Keep it to one step — this saves re-work, it is not extra process.
