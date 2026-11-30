#!/usr/bin/env bash
# Install prompt-preflight by REFERENCE, so the rule is never a stale copy:
# each tool points at the file in this clone, and `git pull` updates them all.
#
# It installs ONLY the shared pre-flight rule. It never writes your personal
# style / presentation config (e.g. Codex deck defaults in ~/.codex/AGENTS.md).
#
# Usage:
#   ./install.sh                 # install the global, all-projects pieces (Kiro), print the rest
#   ./install.sh --project DIR   # also link the per-project pieces (Cursor, Codex) into DIR
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

link() {  # src dest : symlink dest -> src, backing up a real file first
  local src="$1" dest="$2"
  mkdir -p "$(dirname "$dest")"
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    mv "$dest" "$dest.bak.$(date +%s)"
    echo "  backed up existing $dest"
  fi
  ln -sfn "$src" "$dest"
  echo "  linked $dest -> $src"
}

echo "prompt-preflight: installing by reference from $REPO"
echo

echo "Kiro (global, all projects):"
link "$REPO/kiro/steering.md" "$HOME/.kiro/steering/prompt-preflight.md"
echo

PROJECT=""
if [ "${1:-}" = "--project" ] && [ -n "${2:-}" ]; then
  PROJECT="$(cd "$2" && pwd)"
fi

if [ -n "$PROJECT" ]; then
  echo "Cursor (project $PROJECT):"
  link "$REPO/integrations/cursor/prompt-preflight.mdc" "$PROJECT/.cursor/rules/prompt-preflight.mdc"
  echo
  echo "Codex (project $PROJECT):"
  if [ -e "$PROJECT/AGENTS.md" ] && [ ! -L "$PROJECT/AGENTS.md" ]; then
    echo "  $PROJECT/AGENTS.md already exists; not touching it."
    echo "  Add the pre-flight rule with an include or copy from $REPO/integrations/codex/AGENTS.md,"
    echo "  or remove/rename it and re-run to link."
  else
    link "$REPO/integrations/codex/AGENTS.md" "$PROJECT/AGENTS.md"
  fi
  echo
else
  echo "Per-project tools (pass --project DIR to link them):"
  echo "  Cursor: ln -sfn $REPO/integrations/cursor/prompt-preflight.mdc <project>/.cursor/rules/prompt-preflight.mdc"
  echo "  Codex:  ln -sfn $REPO/integrations/codex/AGENTS.md <project>/AGENTS.md   (only if the project has no AGENTS.md)"
  echo
fi

echo "Claude Code (already references this clone, so it auto-updates on pull):"
echo "  add to ~/.claude/settings.json under hooks.UserPromptSubmit[].hooks[]:"
echo "    { \"type\": \"command\", \"command\": \"python3 $REPO/hooks/claude_code_user_prompt_submit.py\" }"
echo
echo "ChatGPT / Grok: paste the rule (they have no file surface):"
echo "  python3 $REPO/preflight/cli.py --rule --chat"
echo
echo "Done. To update every linked tool later:   git -C $REPO pull"
echo "To auto-update daily (macOS/Linux), add to your crontab:"
echo "    0 9 * * *  git -C $REPO pull -q"
