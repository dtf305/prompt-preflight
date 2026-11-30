# Integrations

The same pre-flight discipline, packaged for each tool. Agentic tools that browse a
repo get the full version (reuse context + check the request); chat assistants get
the prompt-correctness half (they don't read files).

| Tool | Mechanism | Where it goes | Full engine? |
|---|---|---|---|
| **Claude Code** | `UserPromptSubmit` hook | `.claude/settings.json` → `hooks/claude_code_user_prompt_submit.py` | Yes (reads transcript) |
| **Kiro** | Steering | global `~/.kiro/steering/` or workspace `.kiro/steering/` | Rule only (CLI optional) |
| **Cursor** | Rules | **User Rules** (global) or `.cursor/rules/*.mdc` | Rule only |
| **Codex** | `AGENTS.md` | global `~/.codex/AGENTS.md` or repo root | Rule only (CLI optional) |
| **ChatGPT** | Custom Instructions | Settings → Personalization, or a Project / Custom GPT | Rule only (chat version) |
| **Grok** | Custom Instructions | Grok settings → Personalize | Rule only (chat version) |

Each folder has the paste-ready file and a short README with the exact steps and a
one-line test. The **full engine** (`preflight/cli.py`, which reads the real session
transcript so the agent is told exactly which files it already read) is wired for
Claude Code today; Kiro/Cursor/Codex can call it from a shell for an exact manifest,
and every tool gets the rule-based discipline regardless.

## Test any of them the same way

Give the tool some context (or let the agent read a file or two), then send a vague
follow-up - **`fix it`**. With the rule active it asks one concise question (which
file, what change, how we'll know it's done) instead of guessing or re-exploring.
Remove the rule and ask again: the behaviour flipping with the rule is the proof.

> Paths and front-matter can change between tool versions. If a tool rejects the
> file, use its in-app rules/instructions box (the "universal" option in each
> README) - that always works - and check the tool's current docs for the file path.
