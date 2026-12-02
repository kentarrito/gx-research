# 08 Does a simplified collision model mis-rank configurations?

**Proposal (summary):** for ≥2 local equilibrium shapes, compare CGYRO's accurate (Sugama) and simplified (Lorentz) collision models at matched
physical collision rates; scan collisionality and gradients near critical; evaluate γ, saturated Q and zonal flows; look for a ranking flip.
Success: a reproducible ranking reversal or ≥10% shift of the nonlinear critical gradient with a mechanism; or, if differences are small,
the range where the simple model keeps the ranking.

| Criterion | Assessment |
|---|---|
| Cost | ~1000-3000 GPU-h (~$1000-3000) for the nonlinear critical-gradient part; linear part cheap |
| Task/goal clear? | Yes (binary ranking outcome, ≥10% threshold) |
| LLM can grade? | Yes, given error bars on Q and on the fitted critical gradient |
| Open question? | The "ranking flip" angle is open; collision-model effects on flux themselves are known |
| Can GX do it? | **No.** GX has only the Dougherty operator (per-species `vnewk`). This is a CGYRO (or GENE/GS2/stella) project |

## Literature
- CGYRO `COLLISION_MODEL`: 1 = Lorentz ee+ei, 2 = Connor, 4 = Sugama (most accurate), 5 = simple Lorentz (fastest). [CGYRO input list](https://gafusion.github.io/doc/cgyro/cgyro_list.html)
- Pan & Ernst (GENE): exact linearized Landau vs Sugama: TEM electron heat flux with the exact operator ~68% higher on average (PRE letter);
  similar near threshold, larger further above; Sugama overestimates neoclassical ion heat flux by 20-25%. [PRE 103 L051202](https://link.aps.org/accepted/10.1103/PhysRevE.103.L051202), [OSTI 1799694](https://www.osti.gov/biblio/1799694)
- Improved Sugama operator better approximates Coulomb collisions for pedestal TEM. [arXiv 2202.06293](https://arxiv.org/pdf/2202.06293)
- Sugama vs Lorentz strongly affects particle transport predictions (C-Mod). [arXiv 2006.06798](https://arxiv.org/pdf/2006.06798)
- GX paper: Dougherty used; TEM agreement with stella/GS2 weaker than ITG.

Open: whether these known 10-70% flux differences are *shape-dependent enough* to flip a design ranking. Not found published.

## Cost/feasibility
- CGYRO GPU build needs the NVIDIA HPC SDK (OpenACC); single-node GPU runs are supported; the largest CGYRO benchmark (nl03) needs ~560 GB GPU
  memory, so only small/medium local cases fit 1-4 GPUs. Sugama matrices add memory. [CGYRO performance](https://gafusion.github.io/doc/performance.html), [arXiv 2205.09682](https://export.arxiv.org/abs/2205.09682)
- Nonlinear critical gradient: 2 shapes x 2 models x ~5 gradients x 2-3 collisionalities = 40-60 kinetic-electron nonlinear runs, each plausibly
  20-50 GPU-h -> **1000-3000 GPU-h**. Linear-only version (γ and linear thresholds): ~50 GPU-h, but then it is not about turbulence.
- Plus CGYRO setup/validation time (~days).

## Clarity / evaluability
Clear and gradable: ranking reversal with non-overlapping error bars, Δ(critical gradient) ≥10% with fitted uncertainties. Needs pre-registration of
collision-frequency matching (CGYRO `NU_EE` and species ν definitions) and the critical-gradient fitting rule (e.g. linear fit of Q above threshold).

## Verdict
Scientifically the most clearly "open" phrasing, but it is out of scope for a GX repo and the most expensive. A cheap GX-side proxy (Dougherty with
GX vs Sugama with CGYRO) would mix code differences with model differences and is not recommended. Keep as a separate CGYRO project if ever.
