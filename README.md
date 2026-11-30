# prompt-preflight

A write-time check that makes a coding request **correct** and stops the AI tool
from **re-looking-up things it already has**. It closes the loop after an audit:
the audit shows *how* you prompt; this fixes the prompt at the moment it runs.

One shared engine, three thin adapters. Standard library only, **no network, no
stored prompt text** - it reads the *structure* of the prompt and the session
transcript (which files were read, which searches ran) and returns a short block of
context to inject so the agent reuses what it has.

```
[prompt-preflight]
Context already gathered in this session - REUSE it; do not re-read these files or re-run these searches unless you changed them:
  Files already read: app/server.py, app/db.py
  Searches already run: TenantAuth
Prompt check - the request is missing: no definition of done (...). Infer it from the context above if you can; otherwise ask one concise question before broad exploration.
```

## What it does

1. **Anti-re-lookup.** Builds a manifest of files already read, files edited, and
   searches already run this session, and tells the agent to reuse them. It also
   resolves bare filenames in the request to real repo paths so the agent opens
   them directly instead of searching.
2. **Prompt correctness.** Lints the request for a **target** (file/function/symbol),
   a **goal** (an action verb), and a **definition of done** (a test or behaviour),
   and names what's missing. "Augment silently" - it never blocks; it only adds
   context.

## Surfaces

| Surface | How | File |
|---|---|---|
| **Claude Code** | `UserPromptSubmit` hook injects `additionalContext` | `hooks/claude_code_user_prompt_submit.py` |
| **Kiro** | always-on steering doc (+ optional agent hook running the CLI) | `kiro/` |
| **Cursor** | Rules (User Rules or `.cursor/rules/*.mdc`) | `integrations/cursor/` |
| **Codex** | `AGENTS.md` (global or repo root) | `integrations/codex/` |
| **ChatGPT** | Custom Instructions / Project / Custom GPT | `integrations/chatgpt/` |
| **Grok** | Custom Instructions | `integrations/grok/` |
| **Portable skill** | `SKILL.md` any skill-aware agent loads | `skill/SKILL.md` |
| **Any tool / CLI** | shared engine on the command line | `preflight/cli.py` |

See `integrations/README.md` for a one-table overview and a per-tool test. Agentic
tools (Claude Code, Kiro, Cursor, Codex) get the full "reuse context + check the
request" discipline; chat assistants (ChatGPT, Grok) get the prompt-correctness half.

### Claude Code

Add to `.claude/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command",
          "command": "python3 /ABS/PATH/prompt-preflight/hooks/claude_code_user_prompt_submit.py" } ] }
    ]
  }
}
```

### CLI

```
python3 preflight/cli.py --prompt-file - --transcript SESSION.jsonl --repo . <<'EOF'
add a /health endpoint to server.py
EOF
```

`--records records.json` (a JSON array of `{"tool","input"}`) substitutes for a
transcript on tools that don't produce one. `--json` emits machine-readable output.
Run as `python3 -m preflight.cli …` or `python3 preflight/cli.py …` - both work.

### Prove it works (no Kiro, no network)

```
python3 preflight/cli.py --self-check
```

Runs built-in scenarios and prints the exact context the engine would inject: the
REUSE block for a session that already read files, the missing-piece check for a
vague request, and nothing at all for a complete request on a fresh session.

## Improving prompts (not just checking them)

The rule tells the agent to **propose and confirm** rather than guess or interrogate:
on a vague request it states the specific task it's about to do (target + change +
how it'll verify) in one line and proceeds unless corrected - with a worked example
baked in. Print the canonical rule for any surface:

```
python3 preflight/cli.py --rule          # agentic tools (Kiro, Cursor, Codex, Claude Code)
python3 preflight/cli.py --rule --chat   # chat assistants (ChatGPT, Grok)
```

### Personalised to how *you* prompt

The audit (`ai-spend-audit`) profiles your own prompt habits (structure only, never
content) and writes a weak-spot profile; feed it in to tune the rule to the things
you actually skip:

```
# in ai-spend-audit, from your real history:
python3 audit.py --preflight-profile ~/preflight-profile.json
# then:
python3 preflight/cli.py --rule --profile ~/preflight-profile.json > ~/.kiro/steering/prompt-preflight.md
```

That closes the loop: **audit** finds how you prompt → **prompt-preflight** enforces
a rule tuned to your weak spots.

## Privacy

Local and standard-library only. No sockets are opened. The prompt text is
inspected in memory and discarded - never stored, logged, or sent anywhere. The
manifest holds tool names and file paths / search patterns only, never file content.

## Test

```
python3 -m unittest discover -s tests -q
```
