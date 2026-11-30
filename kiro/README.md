# Kiro integration

Kiro has no pre-prompt hook equivalent to Claude Code's `UserPromptSubmit`, so the
reliable integration is **steering** (always-on instructions the agent self-applies),
optionally backed by the same `preflight` CLI run from an **agent hook**.

## 1. Steering (always works - this is the one to use)

Kiro steering has two scopes:

- **Global - `~/.kiro/steering/`** - applies to **all** workspaces (IDE + CLI). Use
  this to get the discipline everywhere, once:

  ```
  mkdir -p ~/.kiro/steering && cp kiro/steering.md ~/.kiro/steering/prompt-preflight.md
  ```

- **Workspace - `.kiro/steering/`** - applies to that one project (overrides global
  on conflict):

  ```
  cp kiro/steering.md .kiro/steering/prompt-preflight.md
  ```

`steering.md` has `inclusion: always`, so Kiro loads it on every interaction and the
agent applies the reuse-and-correctness discipline itself - no command execution
required. Notes: global steering covers IDE and CLI, **not** Kiro Web/Mobile (upload
via Configuration Sync for those); and **custom agents** load steering only if their
config includes `"resources": ["file://.kiro/steering/**/*.md"]`. Other inclusion
modes exist if you don't want it always-on: `fileMatch` (+ `fileMatchPattern`),
`manual` (`#prompt-preflight`), and `auto` (`name` + `description`, loaded when the
request matches).

## 2. Agent hook (manual button)

`preflight.kiro.hook` is a ready-made agent hook. Copy it into your project:

```
cp kiro/preflight.kiro.hook .kiro/hooks/preflight.kiro.hook
```

Kiro fires agent hooks on file events (`fileEdited`, `fileCreated`, …) or from a
manual button (`userTriggered`); there is **no prompt-submit trigger**, so this
hook is a manual **"Prompt pre-flight"** button you click before kicking off a
task. Its action asks the agent to apply the reuse-and-correctness discipline, and
- if a shell is available - to run the bundled engine for an exact manifest:

```
python3 /ABS/PATH/prompt-preflight/preflight/cli.py --prompt-file - --records .kiro/preflight-records.json --repo .
```

where `.kiro/preflight-records.json` is a JSON array of the reads/searches done so
far (`[{"tool":"readFile","input":{"path":"src/app.ts"}}, ...]`). The CLI's
`transcript.py` already recognises Kiro-style tool names (`readFile`, `fileSearch`,
`codebase_search`, `str_replace`, …), so the manifest is built the same way as for
Claude Code. The engine makes no network calls and stores nothing.

> **Verify the hook schema against your Kiro version.** `preflight.kiro.hook` uses
> the documented `.kiro.hook` shape (`enabled`, `name`, `description`, `version`,
> `when.type`, `then.type: askAgent`). If your Kiro build (e.g. Agent 0.66.x)
> rejects a key, open an existing hook via the Kiro Hooks UI to see the exact shape
> it writes and adjust - the steering doc in step 1 works regardless and is the
> reliable always-on path.

Everything shares one core (`preflight/core.py`); the Claude Code hook, this Kiro
path, and the portable skill are thin adapters over it.
