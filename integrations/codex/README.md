# Codex (and any AGENTS.md-aware tool)

Codex reads `AGENTS.md` for standing instructions. The same file works for any tool
that follows the AGENTS.md convention.

## Universal (all projects)

Put it in Codex's global config directory:

```
mkdir -p ~/.codex && cat integrations/codex/AGENTS.md >> ~/.codex/AGENTS.md
```

(Appends, so it won't clobber other global instructions. If your Codex build uses a
different global path, put the same content wherever it reads global `AGENTS.md`.)

## Per-project

Drop it at the repo root (or merge into an existing `AGENTS.md`):

```
cat integrations/codex/AGENTS.md >> /path/to/project/AGENTS.md
```

Codex also discovers `AGENTS.md` in subdirectories, so you can scope it to part of a
monorepo.

## Testing it

In a project where Codex has already read a file or two, give it a vague task - e.g.
**`fix it`**. With the instructions active it should ask one concise question
(which file, what change, how we'll know it's done) and reuse what it already read,
rather than re-exploring. Remove the lines and ask again to compare.

## Optional: the real engine

Codex can run shell commands, so it can call the bundled engine for an exact manifest
instead of reconstructing it. Clone this repo and add to the AGENTS.md above:

> Before a task, run `python3 /PATH/prompt-preflight/preflight/cli.py --self-check`
> to recall the pre-flight output format, then apply the same discipline to the
> current request.
