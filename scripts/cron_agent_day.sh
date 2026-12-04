#!/usr/bin/env bash
# Daily entry point of the GX agent loop, run by cron at 06:00 JST (21:00 UTC of the previous day; EC2 clock is UTC, Japan has no DST).
# usage: bash scripts/cron_agent_day.sh [MAX_LOOPS=8]          # foreground; cron detaches it
#        bash scripts/cron_agent_day.sh --install [MAX_LOOPS]   # add/replace the crontab line (idempotent)
#        bash scripts/cron_agent_day.sh --uninstall             # remove the crontab line
# The day runs loops until MAX_LOOPS or the 5 USD/JST-day cap (agentloop/config.py), whichever comes first. Since 2026-12-05
# it works through the problems in agentloop/problems.py in order (BC: 4 loops / 2.5 USD, then NT: 4 loops / 2.5 USD).
# Phone pushes (ntfy, SEIMEI_plasma/scripts/notify.sh) come from the orchestrator: day started, every loop (SUCCESS / RESULT /
# NO CLEAR RESULT / NO RUN / FAILED), day done. This wrapper only pushes when the day cannot start or the process dies.
# Log: .agentloop/<JST date>/day.log (appended), cron's own output: .agentloop/cron.log.
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
TAG="# gx-agentloop-daily"
NOTIFY="$HOME/SEIMEI_plasma/scripts/notify.sh"
PY="$HOME/.venv-gxagent/bin/python"

if [ "${1:-}" = "--install" ]; then
  L=${2:-8}
  line="0 21 * * * bash $REPO/scripts/cron_agent_day.sh $L >> $REPO/.agentloop/cron.log 2>&1 $TAG"
  ( crontab -l 2>/dev/null | grep -v "$TAG"; echo "$line" ) | crontab -
  crontab -l | grep "$TAG"; exit 0
fi
if [ "${1:-}" = "--uninstall" ]; then
  crontab -l 2>/dev/null | grep -v "$TAG" | crontab -; echo "removed"; exit 0
fi

LOOPS=${1:-8}
export PATH="$HOME/.venv-gxagent/bin:/usr/local/bin:/usr/bin:/bin"
cd "$REPO"
D=$(TZ=Asia/Tokyo date +%F); mkdir -p ".agentloop/$D"; LOG=".agentloop/$D/day.log"
fail() { echo "$(date -u +%FT%TZ) $1"; bash "$NOTIFY" send "gx-agent $D: day NOT started" "$1" high; exit 1; }

exec 9> .agentloop/day.lock
flock -n 9 || fail "another agent day is still running (lock .agentloop/day.lock); today's run skipped"
[ -x "$PY" ] || fail "missing $PY"
[ -s "$HOME/.ntfy_topic" ] || echo "warning: no ~/.ntfy_topic, pushes will fail"
[ -d .agentloop/gx_src ] || git clone -q https://bitbucket.org/gyrokinetics/gx .agentloop/gx_src || fail "GX source clone failed"
crontab -l 2>/dev/null | grep -q gx-agentloop-watchdog || "$PY" -m agentloop.watchdog --install
git pull -q --ff-only origin main || echo "warning: git pull --ff-only failed (local changes?); running on the local checkout"

echo "$(date -u +%FT%TZ) starting day $D, max $LOOPS loops" | tee -a "$LOG"
t0=$(date +%s)
"$PY" -m agentloop.orchestrator --loops "$LOOPS" >> "$LOG" 2>&1
rc=$?
echo "$(date -u +%FT%TZ) orchestrator exit $rc after $(( ($(date +%s) - t0) / 60 )) min"
# the orchestrator catches its own errors and pushes "day done"; a non-zero exit means it died before that (import error, kill, OOM)
[ $rc -eq 0 ] || bash "$NOTIFY" send "gx-agent $D: orchestrator DIED (exit $rc)" \
  "after $(( ($(date +%s) - t0) / 60 )) min, maybe without its own day-done push. Check $LOG; the watchdog destroys orphaned instances within ~25 min." high
exit $rc
