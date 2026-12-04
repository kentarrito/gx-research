"""Research problems the daily loop works on, in order (user 2026-12-05: 4 loops on the BC problem, then 4 on idea 01;
each problem gets at most half of the day's cap, so the first cannot eat the second's money).

`key` is stored in every experiment record (registry `problem`), so each planner sees only its own problem's history.
Change the schedule here; `--problems bc,nt` on the orchestrator selects a subset (tests, a one-problem day).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from . import config as C


@dataclass
class Problem:
    key: str           # short tag, also in push titles ("[BC]")
    idea: str          # notes/research_ideas/<file>
    loops: int         # max loops per day
    usd: float         # max USD per day (counted against the cap like everything else)
    goal: str


BC_GOAL = f"""Problem BC (notes/research_ideas/03_low_shear_boundary_conditions.md): at low magnetic shear, which GX parallel
boundary condition (`[Domain] boundary`: "linked" twist-and-shift, "periodic"/"forced periodic", and for VMEC geometry
"exact periodic", "continuous drifts", "fix aspect") and which flux-tube length give accurate results at the lowest GPU cost?

The LINEAR phase is finished (experiments E20261202-03 .. E20261204-08 in the registry; summary in
notes/agents/feedback/001_*.md). Do not plan more linear gamma(ky) experiments unless a nonlinear result needs one.

NEW SCOPE (user decision 2026-12-05): NONLINEAR runs with adiabatic electrons. Metric: time-averaged ion heat flux
Q_i (Q_GB) after saturation, plus its spectrum Q(ky) when useful. Questions, roughly in this order:
 1. What does a low-shear nonlinear run cost on our GPU and does it saturate? Measure s/step with a short run before a
    long one; never guess the runtime of a 1-2 h job.
 2. At matched tube length, does the BC choice change Q beyond its statistical error?
 3. How does Q converge with tube length (npol / nperiod) for linked vs periodic? (Linear needed npol~10.)
 4. Does "exact periodic" (VMEC) differ in Q the way it differed in linear gamma (up to 37 % at ky 0.3-0.5)?
Base inputs: /workspace/gx/benchmarks/nonlinear/cyclone/cyclone_miller_adiabatic_electrons.in (Miller; 7 min on a 3090
at its default resolution and t_max=400; lower shat for low shear, and set jtwist or x0 explicitly and identically in
every compared run, see notes/agents/reviewer/007_*.md) and /workspace/gx/benchmarks/nonlinear/w7x/w7x_adiabatic_electrons.in
(VMEC W7-X, wout_w7x.nc in the same folder; GX paper: ~28 min on one A100, so roughly 1 h on a 3090).
Limits: one job <= {C.JOB_MAX_MIN} GPU-min, one experiment <= {C.LOOP_GPU_MIN} GPU-min on one RTX 3090-class GPU.
Pre-register the averaging window (after saturation), the saturation test and the error bar (block average over
correlated samples; the honest error of a time-averaged Q is ~5-10 %), and put thresholds above 2x the error bar.
Reduced resolution is acceptable for a BC comparison if every compared run uses the same resolution; say so in the
plan. Each experiment is one small, verifiable step that the next one builds on."""

NT_GOAL = f"""Problem NT (notes/research_ideas/01_negative_triangularity_electron_model.md): does negative triangularity
(delta < 0) reduce ITG growth and turbulent heat flux, and how does that depend on the magnetic shear?

Scope (user decision 2026-12-05): ADIABATIC electrons only for now (kinetic electrons cost ~120x and are out of
scope until the adiabatic picture is clear). Miller geometry from GX's Cyclone inputs:
/workspace/gx/benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in (linear) and
/workspace/gx/benchmarks/nonlinear/cyclone/cyclone_miller_adiabatic_electrons.in (nonlinear). Miller keys: tri, tripri,
akappa, akappri, shat, shift, qinp, rhoc, Rmaj (docs/Inputs.rst); the Cyclone inputs have akappa=1, tri=0.
Fidelity ladder:
 1. Fix and pre-register the delta-variation rule before any run (what else moves with tri: tripri, akappa, shift,
    q; e.g. keep everything else fixed and set tripri consistently), so later scans compare like with like.
 2. Linear delta x shat pre-scan (e.g. delta in -0.4..0.4, shat in 0.2..1.6): gamma_max and ky at max from
    Phi2_kyt (never omega_kxkyt, notes/agents/03_gx_gotchas.md), with a ky/resolution check.
 3. Nonlinear Q_i at a few selected (delta, shat) points with a saturation test and an error bar.
Compare with the published trend (idea file: Merlo 2023 GENE finds delta<0 reduces fluxes at shat>1 but not at low
shear; Singh 2024 with adiabatic electrons). Reproducing that trend in GX is a valid first result.
Limits: one job <= {C.JOB_MAX_MIN} GPU-min, one experiment <= {C.LOOP_GPU_MIN} GPU-min on one RTX 3090-class GPU.
Each experiment is one small, verifiable step that the next one builds on."""

PROBLEMS: Dict[str, Problem] = {
    "bc": Problem("bc", "notes/research_ideas/03_low_shear_boundary_conditions.md", 4, C.DAILY_CAP_USD / 2, BC_GOAL),
    "nt": Problem("nt", "notes/research_ideas/01_negative_triangularity_electron_model.md", 4, C.DAILY_CAP_USD / 2, NT_GOAL),
}
SCHEDULE: List[str] = ["bc", "nt"]          # order within a day


def problem_of(exp: Dict) -> str:
    """Problem key of a registry entry; entries before 2026-12-05 have none and all belong to BC (idea 03)."""
    return exp.get("problem") or ("nt" if "01_negative_triangularity" in str(exp.get("goal", "")) else "bc")
