# 02 Robust stellarator equilibrium with few shape variables and few runs

**Proposal (summary):** start from a public stellarator equilibrium, vary 2-4 boundary Fourier coefficients (VMEC or DESC), search with GX
adiabatic-electron runs scored by **mean and worst case** over several field lines and temperature gradients; refine the best candidate at
high resolution (kinetic electrons if possible). Success: on field lines/gradients *not used in the search*, mean ion Q ≥20% below the
baseline while pre-specified equilibrium-quality constraints hold.

| Criterion | Assessment |
|---|---|
| Cost | ~100-200 A100-h (~$100-250) adiabatic; +100-200 A100-h if kinetic-electron checks |
| Task/goal clear? | Yes once the constraint set and the held-out set are written down; otherwise "quality constraints" is undefined |
| LLM can grade? | Yes (held-out mean Q ratio + constraint checks are numbers) |
| Open question? | Weakly. Kim et al. 2024 already optimized with GX nonlinear Q incl. a 2-field-line objective, gradient and radius scans |
| Can GX do it? | Yes for VMEC `wout` input (`geo_option="vmec"`); DESC needs export to a wout/nc file (Kim et al. did GX+DESC) |

## Literature
- **Kim et al. 2024 JPP 90 905900210** (GX + DESC, SPSA): nonlinear-Q optimization; GX res nx=ny=ntheta=64, (Nm,Nl)=(8,4), a/LT=3, adiabatic e;
  ~3 min per GX evaluation, ~20 h per optimization on one V100. Result: factor 2-4 lower Q across several surfaces and field lines; a
  **multi-α objective** (α=0 and α=πι/4) gave 2-3x lower Q at all α; the critical gradient did **not** improve; they flag single-surface/single-line
  objectives and low-order rational ι as weaknesses and propose Bayesian optimization. [arXiv 2310.18842](https://arxiv.org/html/2310.18842v2)
- **Landreman et al. 2025 JPP 91** (>2x10^5 GX runs over random/optimized stellarators): Q varies by orders of magnitude at fixed gradients;
  key features are flux-surface compression in bad curvature and geodesic curvature. Dataset public (Zenodo 14867777, ~30 GB, HDF5 + GX scripts).
  [arXiv 2502.11657](https://arxiv.org/html/2502.11657v2)
- Multi-flux-surface optimization with an AI surrogate of GX: [arXiv 2609.28730](https://arxiv.org/pdf/2609.28730).

Novelty left: "few DOF + out-of-sample robustness (worst case over α and a/LT) under a small budget". Honest framing: an engineering/robustness
study, not a new physics result. Critical-gradient improvement (Kim et al. could not) would be the real novelty but is not the stated goal.

## Cost estimate
- Per candidate: 4 field lines x 3 gradients = 12 adiabatic runs x ~0.15 A100-h (Landreman: ~8 min/run on A100) ≈ **~1.5-2 A100-h**.
- 2-4 DOF: 40-80 candidates (grid or BO) ≈ 60-160 A100-h. Held-out evaluation (e.g. 4 new α x 2 new gradients, best 3 candidates + baseline) ~10 A100-h.
- High-res refine (Nm,Nl)=(16,8): ~5-10 A100-h. VMEC/DESC runs are CPU, minutes each.
- **Total ~100-200 A100-h ≈ $100-250**; kinetic-electron confirmation of 2 points adds ~40-80 A100-h (stellarator geometry, more Hermite).

## Pre-registration needed
1. Baseline equilibrium (e.g. a QUASR/precise-QA/QH case or W7-X wout shipped with GX), surface, the 2-4 coefficients and their ranges.
2. Constraints: aspect ratio ±x, ι range avoiding low-order rationals, mirror ratio, QS/QI error ≤ baseline, VMEC/DESC force residual, Mercier/magnetic well sign.
3. Search set (α, a/LT) and **held-out set** (different α, different a/LT, maybe another surface) fixed before searching.
4. Success: held-out mean Q ≥20% lower than baseline with error bars, worst-case also not worse, all constraints pass.

## LLM-evaluability
High: every criterion is a number from GX/VMEC output. Risk: an agent may "improve" Q by drifting to a low-order rational ι or a nearly unstable
equilibrium; the constraint list must catch that.

## Open?
Weakly open. Kim et al. covered most of the method; Landreman's dataset and the 2026 surrogate paper make cheap screening possible.
Could reuse the Zenodo dataset to pick the 2-4 coefficients with the largest Q sensitivity before spending GPU time.

## Minimal first step
Run GX on the shipped W7-X `wout` over 4 α x 3 gradients (~2 A100-h) to measure the spread; if the α spread is small, the "robust" angle is weak.
