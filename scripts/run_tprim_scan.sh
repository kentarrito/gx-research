#!/usr/bin/env bash
# Linear ITG drive scan on the Cyclone base case (Miller, adiabatic electrons).
# Usage (on the instance): bash run_tprim_scan.sh [PARALLEL]   -> /workspace/runs/tprim_scan/tprim_<v>/
set -uo pipefail
PAR=${1:-3}
GX=/workspace/gx/gx
BASE=/workspace/gx/benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in
OUT=/workspace/runs/tprim_scan
TPRIMS=${TPRIMS:-"0.8 1.2 1.6 2.0 2.49 3.0"}
mkdir -p "$OUT"
run_one() {
  v=$1; d=$OUT/tprim_$v; mkdir -p "$d"; cd "$d"
  sed -e "s/^ tprim = \[ 2.49,/ tprim = [ $v,/" \
      -e "s/^ fields = true/ fields = false/" -e "s/^ moments = true/ moments = false/" "$BASE" > itg.in
  grep -q "tprim = \[ $v," itg.in || { echo "sed failed for $v"; return 1; }
  ( time $GX itg.in ) > run.log 2>&1
  [ -f itg.out.nc ] && echo "done $v" || echo "FAILED $v (no itg.out.nc; see $d/run.log)"
}
export -f run_one; export GX BASE OUT
printf '%s\n' $TPRIMS | xargs -P "$PAR" -I{} bash -c 'run_one {}'
echo SCAN_DONE
