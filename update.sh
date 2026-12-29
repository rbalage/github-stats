#!/bin/zsh
# Daily local stats refresh (launchd) — uses the logged-in gh CLI token.
set -u
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
cd "$(dirname "$0")" || exit 1
LOG="$HOME/Library/Logs/github-stats.log"
mkdir -p "$(dirname "$LOG")"
{
  echo "=== $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  if ! git pull --rebase --quiet origin main; then
    git rebase --abort 2>/dev/null
    echo "git pull --rebase failed"
    exit 1
  fi
  /usr/bin/python3 collect.py || { echo "collect.py failed"; exit 1; }
  if [ -n "$(git status --porcelain)" ]; then
    git add -A
    git commit -q -m "chore: update stats $(date -u +%Y-%m-%d)"
    if ! git push --quiet origin main; then
      echo "git push failed; retrying after rebase"
      git pull --rebase --quiet origin main && git push --quiet origin main || echo "push retry failed"
    fi
  else
    echo "no changes"
  fi
} >> "$LOG" 2>&1
