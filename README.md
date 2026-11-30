# prompt-preflight

[![tests](https://github.com/dtf305/prompt-preflight/actions/workflows/tests.yml/badge.svg)](https://github.com/dtf305/prompt-preflight/actions/workflows/tests.yml)

> Make a prompt correct before the agent runs, and stop it re-reading what it
> already has. Works in Claude Code, Kiro, Cursor, Codex, ChatGPT, and Grok.

**What it is, in five seconds:** a small rule you add to your AI coding tool. Before
the agent starts, it reuses what it already gathered (instead of re-reading files or
re-asking you) and checks your request actually names what to change, the goal, and
how you will know it is done. If something is missing, it states back the specific
task and proceeds, instead of guessing or wandering off.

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

## Install

Two ways in. Pick one.

**A. Paste it (chat tools, 30 seconds, nothing to clone).** Copy the rule into your
tool's rules box. ChatGPT / Grok: Custom Instructions. Cursor: Settings -> Rules ->
User Rules. The text is in [`TESTER-PACK.txt`](TESTER-PACK.txt), or print it:

```
python3 preflight/cli.py --rule          # agentic tools (Cursor, Kiro, Codex)
python3 preflight/cli.py --rule --chat   # chat tools (ChatGPT, Grok)
```

**B. Install it (coding tools, auto-updates on `git pull`).**

```
git clone https://github.com/dtf305/prompt-preflight ~/prompt-preflight
~/prompt-preflight/install.sh                      # Kiro (global) + prints the rest
~/prompt-preflight/install.sh --project ~/code/app # also link Cursor + Codex for a project
```

Every linked tool follows the clone, so one update refreshes all of them. Make updates
**hands-off** with `--auto-update` (schedules a daily `git pull` via launchd on macOS or
cron on Linux), or do it yourself with `git -C ~/prompt-preflight pull`:

```
~/prompt-preflight/install.sh --auto-update        # set it and forget it
```

The installer links each tool to this clone and never touches your personal style
config. Details in [Install once, stay current](#install-once-stay-current-shared-rule-personal-config-untouched).

Prove it works with no tool and no network:

```
python3 preflight/cli.py --self-check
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

### Prompt templates (start from a complete shape)

Task-type skeletons that already carry a target, a goal, and a definition of done, so
you fill blanks instead of remembering the structure:

```
python3 preflight/cli.py --template list      # bugfix / feature / refactor / debug / test / review / perf
python3 preflight/cli.py --template bugfix
```

### Measure the waste it prevents

Count the files re-read and searches repeated in a session (the re-lookups pre-flight
removes), with a labelled token estimate:

```
python3 preflight/cli.py --measure --transcript SESSION.jsonl
python3 preflight/cli.py --measure --records records.json --avg-tokens 2500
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

## Install once, stay current (shared rule, personal config untouched)

The rule improves over time, so install it **by reference**, not as a copy. `install.sh`
points each tool at the file in this clone (a symlink, or the Claude Code hook that
runs the repo script), so one `git pull` updates every tool at once.

```
git clone https://github.com/dtf305/prompt-preflight ~/prompt-preflight
~/prompt-preflight/install.sh                      # global pieces (Kiro) + instructions
~/prompt-preflight/install.sh --project ~/code/app # also link per-project pieces (Cursor, Codex)
```

Keep it current:

```
git -C ~/prompt-preflight pull                     # updates every linked tool
# or auto-update daily (crontab):
# 0 9 * * *  git -C ~/prompt-preflight pull -q
```

The installer touches only the shared pre-flight rule. It never writes your personal
style or presentation config (for example a Codex deck default in `~/.codex/AGENTS.md`):
that stays yours and never comes from this repo. If a tool already has a real file where
a link would go, the installer backs it up first.

What references the repo, so it updates on pull:
- **Kiro** `~/.kiro/steering/prompt-preflight.md` -> clone (symlink)
- **Cursor** `<project>/.cursor/rules/prompt-preflight.mdc` -> clone (symlink)
- **Codex** `<project>/AGENTS.md` -> clone (symlink, only when the project has no AGENTS.md)
- **Claude Code** hook runs the repo script directly
- **ChatGPT / Grok** have no file surface, so they are paste-once and update by re-pasting
  `python3 preflight/cli.py --rule --chat` when you want the latest.

## Privacy

Local and standard-library only. No sockets are opened. The prompt text is
inspected in memory and discarded - never stored, logged, or sent anywhere. The
manifest holds tool names and file paths / search patterns only, never file content.

## Test

```
python3 -m unittest discover -s tests -q
```

## License

MIT. See [LICENSE](LICENSE).
