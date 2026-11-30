#!/usr/bin/env bash
# Create the issue labels for this repo. Run once, with gh authenticated:
#   bash scripts/setup-labels.sh [owner/repo]
# Defaults to dtf305/prompt-preflight. Idempotent: --force updates existing labels.
set -euo pipefail
REPO="${1:-dtf305/prompt-preflight}"

label() {  # name color description
  gh label create "$1" --repo "$REPO" --color "$2" --description "$3" --force
}

label "corpus"           "0e8a16" "Add or adjust labelled prompt cases in tests/corpus.py"
label "integration"      "1d76db" "A tool surface: Cursor, Codex, Kiro, Claude Code, etc."
label "rule-wording"     "fbca04" "Changes to the pre-flight rule text (preflight/rule.py)"
label "engine"           "5319e7" "Core lint / manifest / measure logic"
label "docs"             "0075ca" "Documentation"
label "bug"              "d73a4a" "Something is not working"
label "enhancement"      "a2eeef" "New feature or request"
label "good first issue" "7057ff" "Good for newcomers"
label "question"         "d876e3" "A question or discussion"

echo "labels set on $REPO"
