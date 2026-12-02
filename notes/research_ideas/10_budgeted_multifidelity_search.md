# 10 Fixed GPU budget: find low-transport conditions more efficiently than standard search

**Proposal (summary):** pick 2-4 inputs (triangularity, shear, temperature gradient, ...), build a driver that runs GX automatically; compare
random search, standard Bayesian optimization (BO) and multi-fidelity BO (low/high resolution); same physics constraints and total GPU budget
for all; re-verify final candidates at high resolution. Success: over several independent searches, ≤½ the GPU time of standard BO to reach the
same target, or significantly better candidates at equal budget, counting failed jobs, training and verification, excluding over-fitting to
coarse runs.

| Criterion | Assessment |
|---|---|
| Cost | ~150-400 A100-h (~$150-400) for 3 methods x ~10 seeds with adiabatic-electron Miller runs; scales linearly with seeds/budget |
| Task/goal clear? | **Yes**, once the objective, constraint and fidelity levels are fixed |
| LLM can grade? | **Yes, best of the ten**: GPU-seconds to target, success rate over seeds, all logged automatically |
| Open question? | Modestly. MF-BO is mature in ML and used for gyrokinetic *profile* prediction (PORTALS); a reproducible fixed-budget benchmark on GX nonlinear objectives was not found |
| Can GX do it? | Yes (Miller inputs; resolution knobs nx/ny/Nm/Nl/t_max give natural fidelity levels) |

## Literature
- Kim et al. 2024 (GX+DESC, SPSA): SPSA converges poorly near the optimum because the gradient ~ simulation noise; they **propose BO** as future work. [arXiv 2310.18842](https://arxiv.org/html/2310.18842v2)
- PORTALS/MITIM: surrogate-based (BO) flux matching with CGYRO; multi-fidelity BO (analytic -> reduced model -> gyrokinetic). [arXiv 2312.12610](https://arxiv.org/html/2312.12610v2), [APS DPP 2025](https://meetings-archive.aps.org/dpp/2025/zo04/8/)
- Active learning with QuaLiKiz as labeller (Ho et al. 2025; link from search results, not opened). [arXiv 2507.15976](https://www.arxiv.org/pdf/2507.15976)
- GX's own convergence data give ready-made fidelity levels: CBC adiabatic (Nl,Nm)=(4,4) 2.1 min / (4,6) 3.5 min / (4,8) 5.5 min / (8,16) 15 min x4 GPUs
  on A100, with Q = 5.9 / 7.0 / 7.2 / 7.3 (GX paper Table 1) — the low level is biased ~20% low, a realistic MF test.
- Landreman et al. 2025 public dataset (~10^5 GX stellarator runs, Zenodo 14867777) can serve as a **free offline oracle** to debug the search
  code before spending GPU money (single fidelity only, fixed resolution).

## Physics caveat
"Low-transport conditions" over δ, ŝ, a/LT is trivial if a/LT is a free input (Q→0 below the critical gradient). The objective must be fixed,
e.g. minimize Q at fixed a/LT, or maximize the gradient at a fixed Q (critical-gradient-like), with δ, ŝ, κ as design variables and constraints
(e.g. ŝ range, q fixed). Pre-register this.

## Cost estimate
- High fidelity: CBC-like adiabatic (Nl,Nm)=(4,8), t=600: ~4 A100-min (~8 min on a 3090). Low: (4,4), shorter t_max, smaller box: ~1 A100-min.
- Budget per search: e.g. 4 A100-h (≈60 high-fi runs). 3 methods x 10 seeds x 4 A100-h = **120 A100-h**; ground-truth grid for the target
  (e.g. 15x15 high-fi points in 2D) ≈ 15 A100-h; final verification ≈ 10 A100-h. With overheads **~150-400 A100-h**.
- Halve it by using fewer seeds (5) or a cheaper box; or develop entirely on the offline dataset first (cost ≈ $0).

## Pre-registration needed
1. Objective, variables, ranges, constraints, fidelity levels (exact GX inputs), budget unit (GPU-seconds measured from GX logs incl. failures).
2. Target value (e.g. within 10% of the true optimum from the ground-truth grid) and the comparison statistic (median time-to-target over seeds,
   bootstrap CI; "significantly better" = non-overlapping 95% CI).
3. Noise model: Q has 5-10% time-averaging noise; BO must use a noisy GP; the final answer is judged by a fresh high-fi rerun only.

## LLM-evaluability
Highest of all ideas: success is a statistic over logged runs. The main cheat to guard against is choosing the target after seeing results
and counting only successful jobs; both are prevented by the pre-registration and by logging every GX launch.

## Open?
Modestly open as an application benchmark; methodological novelty is low (MF-BO is standard). Good engineering value: the same driver
serves ideas 01, 02 and 03.

## Minimal first step
Write the driver against the Landreman offline dataset (no GPU), then run 1 seed of each method on GX CBC-Miller with a 1 A100-h budget.
