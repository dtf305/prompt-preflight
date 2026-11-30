---
name: prompt-preflight
description: >
  Run before acting on a coding request. Makes the request correct (names a
  target, a goal, and a definition of done) and stops you re-reading files or
  re-running searches you already did this session. Use at the start of any task
  where you have already gathered context, or when a request is short or vague.
---

# Prompt pre-flight

Before you start exploring or editing, spend one step making sure you are not
about to (a) act on an underspecified request or (b) re-gather context you
already have. Wasted re-reads and re-searches are the single biggest avoidable
cost in an agent session.

## If you can run commands

Run the bundled engine (standard library only, no network, nothing stored):

```
python3 /PATH/prompt-preflight/preflight/cli.py \
  --prompt-file - --transcript "$CLAUDE_TRANSCRIPT" --repo . <<'EOF'
<the user's request>
EOF
```

It prints a short `[prompt-preflight]` block: the files and searches you already
have (reuse them — do not re-read), any files the request names resolved to real
paths (open them directly), and any missing piece of the request. Read that block,
then act on it. If your tool has no transcript file, pass `--records records.json`
with a JSON array of `{"tool": "...", "input": {...}}` for the reads/searches done
so far, or skip the flag and rely on the checklist below.

## If you cannot run commands — apply the checklist yourself

1. **Reuse, don't re-fetch.** List the files you have already read and the
   searches you already ran this session. Do not Read or Grep any of them again
   unless you changed the file. Resolve any filename the request names to the
   path you already saw rather than searching for it.
2. **Check the request is complete, then confirm — don't guess, don't interrogate.**
   Does it name a **target** (file/function/symbol), a **goal** (what changes), and a
   **definition of done** (a test to pass, a behaviour to produce)? If any is vague or
   missing, state the specific task you're about to do in one line — target + change +
   how you'll verify it — and proceed unless corrected. Ask an open question only when
   you genuinely can't form a specific interpretation.
   - Example — "fix the auth bug" → "I'll make `login()` reject an expired token with
     401 instead of 500, verified by a new `test_expired_token` — proceeding."
3. **Then act** — go straight to the known files; don't re-explore the repo.

Keep this to one step. The point is to save the re-work, not to add ceremony.
