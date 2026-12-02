# 03 Low magnetic shear: choose a parallel boundary condition that is cheap and accurate

**Proposal (summary):** for low-shear stellarator equilibria compare GX's parallel BCs (generalized twist-and-shift `linked`, `exact periodic`,
`continuous drifts`, ...) with convergence in parallel length and perpendicular box; measure Q error vs a long-tube reference, turbulence
correlation and GPU time; derive an automatic BC-selection rule. Success: on unseen validation cases, Q error ≤10% while total GPU time ≤½
of a fixed standard setting, and show the gain is not artificial suppression at the boundary.

| Criterion | Assessment |
|---|---|
| Cost | ~100-200 A100-h (~$100-250), 1-2 weeks calendar on one GPU |
| Task/goal clear? | **Yes** (reference, error, time are all definable) |
| LLM can grade? | **Yes**: Q error, GPU time, correlation-length check are scripted numbers |
| Open question? | Modestly open (methods/verification): BCs exist, but no systematic GX-based cost/accuracy map + selection rule was found |
| Can GX do it? | Yes, adiabatic electrons, VMEC geometry only for the special BCs |

## GX facts (docs, Inputs page)
`[Domain] boundary`:
- `"linked"` (default): twist-and-shift, generalized for non-axisymmetric geometry (Martin et al. 2018).
- `"forced periodic"`/`"periodic"`: periodic, no cut.
- `"exact periodic"`: cut the tube where `gds21 = 0`, then periodic. **VMEC only.**
- `"continuous drifts"`: cut where `gbdrift0 = 0`, then generalized twist-and-shift. **VMEC only.**
- `"fix aspect"`: cut where y0/x0 hits a target, then generalized twist-and-shift. **VMEC only.**
Related: `zp`/`nperiod` (tube length), `jtwist`, `x0`, `y0`, `[Geometry] which_crossing`, `npol`.
The GX paper (Sec. 4) says a non-twisting flux tube (Ball & Brunner 2021) in GX was "in progress" (not an input option as of the docs read).
W7-X `wout_w7x.nc` ships with the GX repo (`benchmarks/nonlinear/w7x`).

## Literature
- Martin, Landreman et al. 2018 PPCF: generalized twist-and-shift using integrated local shear; periodic or continuous-drift BCs possible
  with a well-chosen length and aspect ratio ~1; drift continuity and exact periodicity cannot both hold; big savings vs the (wrong) axisymmetric BC.
  [arXiv 1803.09049](https://arxiv.org/pdf/1803.09049)
- Ball & Brunner 2021 PPCF: non-twisting flux tube, one case 30x cheaper than the conventional tube. [arXiv 2012.04785](https://arxiv.org/pdf/2012.04785)
- Landreman et al. 2025 used **periodic BCs and a fixed length (75 a)** for all 10^5 tubes; periodic vs twist-and-shift gave R²=0.97 in ln Q and
  0.95 stability agreement — i.e. 3-5% systematic differences exist and were accepted. [arXiv 2502.11657](https://arxiv.org/html/2502.11657v2)
- Local vs global zonal-flow damping in QS stellarators: choice of periodic vs symmetric tube did not change results there. [arXiv 2012.12213](https://arxiv.org/pdf/2012.12213)

## Cost estimate
- Equilibria: 2 for search (W7-X shipped + one low-shear QA/QH, e.g. from the Landreman/QUASR set) + 2 held-out.
- Matrix: 4 BCs x 4 lengths x 2 box widths ≈ 32 runs per equilibrium; adiabatic e, coarse (Nm,Nl)=(8,4): 0.3-1.5 A100-h each (W7-X coarse
  was 28 min on 1 GPU; cost ∝ length). ≈ 30-50 A100-h per equilibrium.
- Long-tube references (the expensive part): 1-2 per equilibrium at 4-8 poloidal turns, 3-10 A100-h each.
- **Total ~100-200 A100-h ≈ $100-250**; on a 3090 ~2x the hours at ~¼ the price.

## Pre-registration needed
1. Reference = longest tube where Q changes <5% on doubling length (state the length). If not reachable, say so; the study then reports relative trends only.
2. "Standard setting" = `linked`, fixed length (e.g. `npol=1` or Landreman's 75 a), fixed box; its GPU time is the denominator.
3. Error metric: |Q - Q_ref|/Q_ref with block-averaged σ; require statistical σ ≤3% (long t_max), otherwise 10% is not resolvable.
4. "No artificial suppression": parallel correlation length of φ must be < half the tube length and the parallel |φ|² profile must not drop at the ends;
   compare kx-ky spectra with the reference.
5. Selection rule from geometric inputs only (local shear integral, location of gds21/gbdrift0 zeros, mirror ratio); test on the 2 held-out equilibria.

## LLM-evaluability
Best of the ten together with 10: all success numbers come from `.out.nc` files and the GPU-time log. Pitfall for an agent: noise. Q of a
single run has 5-10% uncertainty, so "≤10% error" needs the σ requirement above or repeated seeds.

## Open?
Modestly open: the BCs themselves are known; a quantified cost/accuracy map and an automatic rule for GX are not published (search found
nothing 2023-2026). Publishable as a short JPP/PoP methods note; also directly useful for ideas 02 and 10 (cheaper inner loop).

## Minimal first step
W7-X shipped case: run `linked` vs `exact periodic` vs `continuous drifts` at the default length (3 runs, ~1.5 A100-h) and look at Q and
the parallel |φ|² profile.

## Update 2026-12-02 (first agent-loop runs, see agents/02_experiment_log.md E4/E5)
Linear W7-X ITG (adiabatic e, shipped `ITG_w7x` input) took ~215 s per run on a 3090 and gamma_max was identical to 3 digits across the four BCs and across
npol 2-8; the differences sit at ky 0.3-0.9. Two cost/design points for this idea: GPU time did **not** scale with length because `ntheta` was held fixed (a real
length study must scale `ntheta` with `npol`, which does make cost grow with length), and `nkx=1` linear runs cannot test twist-and-shift kx-linking.

