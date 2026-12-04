#!/usr/bin/env bash
# Runs ON the GX instance (shipped by agentloop). One GX job; jobs queue on a GPU lock so only one runs at a time
# (one run saturates the GPU, notes/agents/03_gx_gotchas.md #4). Started detached by the orchestrator.
# usage: run_job.sh <job_dir> <timeout_s> [gx_binary]   (job_dir holds job.in; writes queued/started/done/exit_code/run.log)
# gx_binary defaults to the stock build; patched builds live in /workspace/gx_var/<exp_id>/gx (patch_gx.py)
set -u
d=$1; t=$2; bin=${3:-/workspace/gx/gx}
cd "$d" || exit 2
date -u +%s > queued
exec 9>/workspace/gpu.lock
flock 9
[ -f cancel ] && { echo cancelled > exit_code; date -u +%s > done; exit 0; }
date -u +%s > started
echo "$bin" > gx_binary
timeout --signal=INT --kill-after=60 "$t" "$bin" job.in > run.log 2>&1
rc=$?
echo $rc > exit_code
date -u +%s > done
