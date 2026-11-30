#!/usr/bin/env bash
# Install prompt-preflight by REFERENCE, so the rule is never a stale copy:
# each tool points at the file in this clone, and `git pull` updates them all.
# With --auto-update, a scheduled pull runs for you, so updates are hands-off.
#
# It installs ONLY the shared pre-flight rule. It never writes your personal
# style / presentation config (e.g. Codex deck defaults in ~/.codex/AGENTS.md).
#
# Usage:
#   ./install.sh                         # global pieces (Kiro) + print the rest
#   ./install.sh --project DIR           # also link per-project pieces (Cursor, Codex)
#   ./install.sh --auto-update           # also schedule a daily `git pull` (hands-off updates)
#   ./install.sh --project DIR --auto-update
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT=""
AUTO=0
TRACK="stable"   # the reviewed release branch; override with --branch
while [ $# -gt 0 ]; do
  case "$1" in
    --project) PROJECT="$(cd "$2" && pwd)"; shift 2 ;;
    --auto-update) AUTO=1; shift ;;
    --branch) TRACK="$2"; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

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

# Track the reviewed release branch if it exists, so installs follow vetted changes.
git -C "$REPO" fetch -q origin 2>/dev/null || true
if git -C "$REPO" rev-parse --verify --quiet "origin/$TRACK" >/dev/null 2>&1; then
  git -C "$REPO" checkout -q "$TRACK" 2>/dev/null || true
  git -C "$REPO" pull -q 2>/dev/null || true
  echo "tracking the reviewed '$TRACK' branch (override with --branch NAME)"
else
  echo "tracking '$(git -C "$REPO" rev-parse --abbrev-ref HEAD 2>/dev/null || echo main)' (no '$TRACK' branch yet)"
fi
echo

echo "Kiro (global, all projects):"
link "$REPO/kiro/steering.md" "$HOME/.kiro/steering/prompt-preflight.md"
echo

if [ -n "$PROJECT" ]; then
  echo "Cursor (project $PROJECT):"
  link "$REPO/integrations/cursor/prompt-preflight.mdc" "$PROJECT/.cursor/rules/prompt-preflight.mdc"
  echo
  echo "Codex (project $PROJECT):"
  if [ -e "$PROJECT/AGENTS.md" ] && [ ! -L "$PROJECT/AGENTS.md" ]; then
    echo "  $PROJECT/AGENTS.md already exists; not touching it."
    echo "  Copy the rule from $REPO/integrations/codex/AGENTS.md, or remove/rename and re-run."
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
echo "ChatGPT / Grok have no file surface, so they are paste-once (and cannot auto-update):"
echo "  python3 $REPO/preflight/cli.py --rule --chat"
echo

if [ "$AUTO" = 1 ]; then
  echo "Auto-update (daily):"
  os="$(uname -s)"
  if [ "$os" = "Darwin" ]; then
    PLIST="$HOME/Library/LaunchAgents/com.dtf.prompt-preflight-update.plist"
    mkdir -p "$HOME/Library/LaunchAgents"
    cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.dtf.prompt-preflight-update</string>
  <key>ProgramArguments</key>
    <array><string>/usr/bin/git</string><string>-C</string><string>$REPO</string><string>pull</string><string>-q</string></array>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>9</integer><key>Minute</key><integer>0</integer></dict>
  <key>RunAtLoad</key><true/>
</dict></plist>
PL
    launchctl unload "$PLIST" 2>/dev/null || true
    launchctl load "$PLIST" 2>/dev/null \
      && echo "  installed a launchd agent (daily 9am + on login): $PLIST" \
      || echo "  wrote $PLIST (run 'launchctl load $PLIST' to activate)"
    echo "  remove with:  launchctl unload $PLIST && rm $PLIST"
  else
    if command -v crontab >/dev/null 2>&1; then
      line="0 9 * * * git -C $REPO pull -q"
      ( crontab -l 2>/dev/null | grep -vF "$REPO pull" ; echo "$line" ) | crontab -
      echo "  added a daily cron job (9am):  $line"
      echo "  remove with:  crontab -e   (delete the prompt-preflight line)"
    else
      echo "  cron not found; add this to your scheduler:  0 9 * * * git -C $REPO pull -q"
    fi
  fi
  echo
else
  echo "Keep it current manually:   git -C $REPO pull"
  echo "Or make updates hands-off:   re-run with --auto-update"
fi
echo "Done."
