#!/usr/bin/env bash
# Runs ON the GX instance (shipped by agentloop). One GX job; jobs queue on a GPU lock so only one runs at a time
# (one run saturates the GPU, notes/agents/03_gx_gotchas.md #4). Started detached by the orchestrator.
# usage: run_job.sh <job_dir> <timeout_s>      (job_dir holds job.in; writes queued/started/done/exit_code/run.log)
set -u
d=$1; t=$2
cd "$d" || exit 2
date -u +%s > queued
exec 9>/workspace/gpu.lock
flock 9
[ -f cancel ] && { echo cancelled > exit_code; date -u +%s > done; exit 0; }
date -u +%s > started
timeout --signal=INT --kill-after=60 "$t" /workspace/gx/gx job.in > run.log 2>&1
rc=$?
echo $rc > exit_code
date -u +%s > done
