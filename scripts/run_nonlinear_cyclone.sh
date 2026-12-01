#!/usr/bin/env bash
# Nonlinear ITG turbulence, Cyclone base case (Miller, adiabatic electrons), GX's own benchmark input.
# Usage (on the instance): nohup bash run_nonlinear_cyclone.sh > /workspace/nl_cyclone.log 2>&1 &
set -uo pipefail
D=/workspace/runs/nl_cyclone; mkdir -p "$D"; cd "$D"
cp /workspace/gx/benchmarks/nonlinear/cyclone/cyclone_miller_adiabatic_electrons.in nl.in
( time /workspace/gx/gx nl.in ) > run.log 2>&1
ls -la
python /workspace/gx/post_processing/heat_flux.py nl.out.nc 2>&1 | tail -3 || true
echo NL_DONE
