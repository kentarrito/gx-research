#!/usr/bin/env bash
# Launch one research day of the GX agent loop, detached, with a phone push when it ends (ntfy via SEIMEI_plasma/scripts/notify.sh).
# usage: bash scripts/run_agent_day.sh [LOOPS=2] [extra orchestrator args, e.g. --no-reranker]
# Log: .agentloop/<JST date>/day.log ; tracked outputs: results/agent_loop/<date>/, results/agent_loop/experiments/, notes/agents/<role>/
# Prereqs: ~/.venv-gxagent (seimei installed -e from ~/SEIMEI_plasma, no torch GPU), ~/.venv-vast/bin/vastai keyed, ~/.ntfy_topic,
#          .agentloop/gx_src (git clone https://bitbucket.org/gyrokinetics/gx), watchdog cron (python -m agentloop.watchdog --install).
set -euo pipefail
cd "$(dirname "$0")/.."
LOOPS=${1:-2}; shift || true
D=$(TZ=Asia/Tokyo date +%F); mkdir -p .agentloop/$D
[ -d .agentloop/gx_src ] || git clone -q https://bitbucket.org/gyrokinetics/gx .agentloop/gx_src
crontab -l 2>/dev/null | grep -q gx-agentloop-watchdog || ~/.venv-gxagent/bin/python -m agentloop.watchdog --install
nohup bash ~/SEIMEI_plasma/scripts/notify.sh run "gx-agent day $D" .agentloop/$D/day.log -- \
  ~/.venv-gxagent/bin/python -m agentloop.orchestrator --loops "$LOOPS" "$@" > /dev/null 2>&1 &
echo "started: pid $! (notify wrapper), log .agentloop/$D/day.log"
