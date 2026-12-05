#!/usr/bin/env bash
# Daily Claude Code review of the GX agent loop (user 2026-12-05): headless `claude -p` on this EC2 reads the day's results and logs,
# writes notes/agents/claude_review/<JST date>.md, adds/closes feedback items in notes/agents/feedback/, commits + pushes to main.
# It may edit only notes/agents/** (tool allowlist below); code problems are reported to the user, not fixed.
# usage: bash scripts/claude_daily_review.sh [JST_DATE]          # foreground; default = today (JST)
#        bash scripts/claude_daily_review.sh --install           # crontab 04:00 UTC = 13:00 JST (idempotent)
#        bash scripts/claude_daily_review.sh --uninstall
# Prompt: scripts/claude_daily_review_prompt.md (DAY_JST is substituted). Log: .agentloop/<date>/claude_review.log.
# Phone push (ntfy, SEIMEI_plasma/scripts/notify.sh) with the review's last "PUSH:" line, or a FAILED/skipped push.
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
TAG="# gx-claude-review-daily"
NOTIFY="$HOME/SEIMEI_plasma/scripts/notify.sh"
CLAUDE="$HOME/.local/bin/claude"

if [ "${1:-}" = "--install" ]; then
  line="0 4 * * * bash $REPO/scripts/claude_daily_review.sh >> $REPO/.agentloop/claude_review_cron.log 2>&1 $TAG"
  ( crontab -l 2>/dev/null | grep -v "$TAG"; echo "$line" ) | crontab -
  crontab -l | grep "$TAG"; exit 0
fi
if [ "${1:-}" = "--uninstall" ]; then
  crontab -l 2>/dev/null | grep -v "$TAG" | crontab -; echo "removed"; exit 0
fi

D=${1:-$(TZ=Asia/Tokyo date +%F)}
export PATH="$HOME/.local/bin:$HOME/.venv-gxagent/bin:/usr/local/bin:/usr/bin:/bin"
cd "$REPO"
mkdir -p ".agentloop/$D"; LOG=".agentloop/$D/claude_review.log"
say() { bash "$NOTIFY" send "$1" "$2" "${3:-default}"; }

exec 9> .agentloop/day.lock
if ! flock -n 9; then
  say "gx claude review $D: skipped" "the agent day still holds .agentloop/day.lock at $(date -u +%H:%M) UTC; run it by hand later: bash scripts/claude_daily_review.sh $D"
  exit 0
fi
flock -u 9     # only checked: holding it would block tomorrow's day if the review hung
git pull -q --ff-only origin main || echo "warning: git pull --ff-only failed; reviewing the local checkout"

ALLOWED=(Read Grep Glob
  "Edit(notes/agents/**)" "Write(notes/agents/**)"
  "Bash(git status:*)" "Bash(git add notes/agents:*)" "Bash(git commit:*)" "Bash(git push origin main:*)"
  "Bash(git pull --rebase origin main:*)" "Bash(git log:*)" "Bash(git diff:*)" "Bash(git show:*)"
  "Bash(ls:*)" "Bash(cat:*)" "Bash(head:*)" "Bash(tail:*)" "Bash(grep:*)" "Bash(wc:*)" "Bash(jq:*)" "Bash(find:*)"
  "Bash(python3 -c:*)" "Bash($HOME/.venv-gxagent/bin/python -m agentloop.report:*)" "Bash(cd:*)" "Bash(date:*)")
PROMPT=$(sed "s/DAY_JST/$D/g" scripts/claude_daily_review_prompt.md)

echo "$(date -u +%FT%TZ) claude review of $D starting" >> "$LOG"
t0=$(date +%s)
timeout 50m "$CLAUDE" -p "$PROMPT" --permission-mode dontAsk --allowedTools "${ALLOWED[@]}" >> "$LOG" 2>&1
rc=$?
min=$(( ($(date +%s) - t0) / 60 ))
echo "$(date -u +%FT%TZ) claude exit $rc after $min min" >> "$LOG"
msg=$(grep -E '^PUSH: ' "$LOG" | tail -1 | cut -c7-)
if [ $rc -eq 0 ] && [ -n "$msg" ]; then
  say "gx claude review $D" "$msg (notes/agents/claude_review/$D.md, $min min)"
else
  say "gx claude review $D: FAILED (exit $rc)" "after $min min, no PUSH line. Log: $LOG" high
fi
exit $rc
