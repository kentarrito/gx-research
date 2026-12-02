# 07 For which β can compressional δB∥ be neglected?

**Proposal (summary):** same local equilibrium with (i) electrostatic, (ii) φ + A∥, (iii) φ + A∥ + δB∥; linear β x ŝ scan first, then
nonlinear runs at points with large and small model differences; separate "change the fluctuation model" from "change β with a consistent
equilibrium (β')". Success: predict on independent cases where dropping δB∥ errs >20% or stays ≤10% in Q; if linear γ differences do not explain
the nonlinear error, show why.

| Criterion | Assessment |
|---|---|
| Cost | ~300-800 A100-h (~$300-800); high risk of non-saturating runs near KBM |
| Task/goal clear? | Yes (three models, thresholds); needs explicit β' consistency rule |
| LLM can grade? | Yes if runs saturate; a run that does not saturate must count as "fail/undetermined", not as a number |
| Open question? | Partly. δB∥ importance for KBM/hKBM is established (Joiner 2010, STEP 2024); a quantitative "omission error map" for conventional aspect ratio is less covered |
| Can GX do it? | Yes: `beta`, `fapar`, `fbpar` (`[Physics]`); EM requires kinetic electrons |

## Literature
- Kennedy et al. 2024 NF 64 086049 (STEP): the hybrid KBM **needs δB∥ to be linearly unstable**; transport in local EM simulations is not *only*
  δB∥ physics. [arXiv 2402.10583](https://arxiv.org/html/2402.10583v2)
- Giacomin et al. (STEP, nonlinear): hKBM-driven fluxes exceed available heating by orders of magnitude without flow shear; removing δB∥ is used
  as a diagnostic, not physics. [UKAEA preprint](https://scientific-publications.ukaea.uk/wp-content/uploads/UKAEA-STEP-PR2310.PDF)
- STEP β-scan: abrupt ~100x flux jump in β_e ∈ [0.02, 0.03]; saturation possible at other β if β' is scaled consistently. [arXiv 2607.12682](https://arxiv.org/pdf/2607.12682)
- MAST-U reactor-relevant EM turbulence. [arXiv 2611.00218](https://arxiv.org/pdf/2611.00218)
- Theory on δB∥ and its near-cancellation with the ∇B drift (the usual trick when dropping δB∥ is to also drop/modify the ∇B drift): Joiner et al.
  2010 PoP; gyrokinetic field-theory discussion [arXiv 2405.18985](https://arxiv.org/pdf/2405.18985).
- GX paper validated the ITG->KBM linear transition vs GS2 with kinetic electrons (Fig. 3); no published GX nonlinear δB∥ study found.

Open niche: a predictive rule (β, ŝ, α_MHD) for the Q error of dropping δB∥ (with and without the ∇B-drift compensation) in conventional
tokamak parameters. Useful, moderately novel.

## Cost estimate
- Linear: β {0.1, 0.3, 0.5, 1, 1.5, 2}% x ŝ {0.4, 0.8, 1.2, 1.6} x 3 models, kinetic e: ~72 linear runs, ~0.1-0.3 A100-h each ≈ 10-20 A100-h.
- Nonlinear: 4-6 (β, ŝ) points x 3 models = 12-18 runs; EM kinetic-electron runs ≥ the 10.6 A100-h CBC figure, more near KBM (smaller Δt,
  larger boxes) -> 15-40 A100-h each ≈ **200-700 A100-h**.
- Plus 2 held-out points and failed/runaway runs: **~$300-800 total**.

## Pre-registration needed
1. β' rule: (a) fluctuation-model comparison at fixed geometry (β' fixed), (b) self-consistent β' = f(β) — reported separately (the proposal says so; keep it).
2. "Dropping δB∥" variants: `fbpar=0` only, and `fbpar=0` + ∇B-drift compensation if GX supports it (not in the docs; may need a patch).
3. Saturation criterion: Q stationary over the last ≥40% of t_max (trend <x% per 100 a/v_ti); otherwise label "no saturation".
4. Error metric and held-out points defined in advance.

## LLM-evaluability
Good for the decision rule, but agents will be tempted to average non-saturated traces; the saturation check must be part of the grader.

## Open?
Partly open. Higher value than 04/06, but the most expensive GX-only idea and the most likely to hit numerical trouble (runaway KBM, small Δt).

## Minimal first step
Linear β scan at CBC with 3 models (~10 A100-h) to locate where δB∥ changes γ by >10%; decide on nonlinear points only after measuring one
EM kinetic-electron nonlinear run on our GPU.
