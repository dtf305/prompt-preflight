# Cursor

Cursor calls these **Rules**. Two ways to install prompt-preflight:

## Universal (all projects) - User Rules

Cursor → **Settings → Rules → User Rules**. Paste the body of `prompt-preflight.mdc`
(the text under the front matter). User Rules apply to every project automatically.

## Per-project - a rule file

Copy the rule into the project you want it in:

```
mkdir -p .cursor/rules && cp integrations/cursor/prompt-preflight.mdc .cursor/rules/prompt-preflight.mdc
```

The front matter `alwaysApply: true` makes Cursor load it on every request in that
project. (Older Cursor versions use a single `.cursorrules` file at the repo root
instead - paste the same body there if your version doesn't show a `.cursor/rules/`
folder.)

## Testing it

Give Cursor's agent a deliberately vague request in a project where it has already
read a file or two - e.g. **`fix it`**. With the rule active it should ask one
concise question (which file, what change, how we'll know it's done) instead of
grepping the repo. Remove the rule and ask again to see the difference.
