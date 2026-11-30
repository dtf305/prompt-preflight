#!/usr/bin/env bash
# Protect main: require the CI checks to pass and the branch to be up to date
# before merging. Run once, with gh authenticated as a repo admin:
#   bash scripts/setup-branch-protection.sh [owner/repo]
# The 'tests' workflow must have run at least once so the check contexts exist.
set -euo pipefail
REPO="${1:-dtf305/prompt-preflight}"

gh api -X PUT "repos/$REPO/branches/main/protection" \
  -H "Accept: application/vnd.github+json" \
  --input - <<'JSON'
{
  "required_status_checks": { "strict": true, "contexts": ["test (3.9)", "test (3.12)"] },
  "enforce_admins": false,
  "required_pull_request_reviews": null,
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON

echo "branch protection set on $REPO:main"
