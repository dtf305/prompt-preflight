# Kiro integration

Kiro has no pre-prompt hook equivalent to Claude Code's `UserPromptSubmit`, so the
reliable integration is **steering** (always-on instructions the agent self-applies),
optionally backed by the same `preflight` CLI run from an **agent hook**.

## 1. Steering (always works)

Copy `steering.md` into your project's `.kiro/steering/` directory:

```
cp kiro/steering.md .kiro/steering/prompt-preflight.md
```

With "Inclusion: always", Kiro reads it on every interaction, so the agent applies
the reuse-and-correctness discipline itself — no command execution required.

## 2. Agent hook (optional, runs the shared engine)

If you want the real manifest (files/searches already used) injected rather than
the agent reconstructing it, add an agent hook that runs the CLI and feeds its
output back into the task. Kiro agent hooks run a command you specify; point it at:

```
python3 /ABS/PATH/prompt-preflight/preflight/cli.py --prompt-file - --records .kiro/preflight-records.json --repo .
```

where `.kiro/preflight-records.json` is a JSON array of the reads/searches done so
far (`[{"tool":"readFile","input":{"path":"src/app.ts"}}, ...]`). The CLI's
`transcript.py` already recognises Kiro-style tool names (`readFile`, `fileSearch`,
`codebase_search`, `str_replace`, …), so the manifest is built the same way as for
Claude Code. The engine makes no network calls and stores nothing.

Everything shares one core (`preflight/core.py`); the Claude Code hook, this Kiro
path, and the portable skill are thin adapters over it.
