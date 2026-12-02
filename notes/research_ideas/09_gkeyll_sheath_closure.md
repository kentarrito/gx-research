# 09 Open field lines: how much does the boundary model change wall heat flux? (Gkeyll)

**Proposal (summary):** reproduce Gkeyll's public sheath-formation case in 1x2v (1 space along B, 2 velocity), scan particle/heat source,
connection length and collisionality; compare the kinetic (logical) sheath boundary with a fluid boundary closure for heat transmission;
add dimensions only for a few checks. Success: identify where the simple closure is off by ≥20% in wall heat flux, validate a correction or
validity condition on unseen cases, close particle and energy balances; do not claim 3D turbulence results from 1D runs.

| Criterion | Assessment |
|---|---|
| Cost | **Cheap**: 1x2v runs are minutes-hours on one GPU (even CPU); whole scan <50 GPU-h (<$50) |
| Task/goal clear? | Only after fixing *which* fluid closure (e.g. γ_e≈5, γ_i≈2.5 sheath heat transmission + Spitzer-Härm with/without flux limiter) |
| LLM can grade? | Yes: energy/particle balance residuals and % error are numbers |
| Open question? | Partly. Kinetic corrections to sheath heat transmission are known (PIC/Vlasov/gyrokinetic); a validated correction formula is a modest contribution |
| Can GX do it? | **No.** GX is a δf flux-tube code without sheaths. This needs Gkeyll (gkylzero), a separate install |

## Literature
- Shi, Hakim et al.: 1D gyrokinetic SOL ELM heat-pulse model in Gkeyll with logical sheath BCs (zero net current each step). [arXiv 1409.2520](https://ar5iv.labs.arxiv.org/html/1409.2520)
- Gkeyll continuum gyrokinetic SOL turbulence with sheath BCs. [arXiv 1610.09056](https://arxiv.org/pdf/1610.09056)
- Gyrokinetic sheath transmission factors: ions ~60% and electrons ~35% above usual predictions due to kinetic effects (code not stated in the snippet). [NF Jan 2024 via DOAJ](https://doaj.org/article/5ff79a940e6e4dc886c1bf2f25e44524)
- Gkeyll vs SOLPS: SOLPS matched with transmission coefficients ≈4.6 (e) and ≈2.9 (i) taken from Gkeyll. [arXiv 2605.22960](https://arxiv.org/pdf/2605.22960), [arXiv 2504.09002](https://arxiv.org/pdf/2504.09002)
- Collisionality dependence of transmission / non-local heat flux (fat tails). [arXiv 1801.01177](https://arxiv.org/pdf/1801.01177)

## Feasibility
- Gkeyll = gkylzero (C/CUDA) + front end; CUDA build documented (`make cuda-build`, `-g` flag to run on GPU). [gkylzero](https://github.com/IceAgee/gkylzero) (mirror; use the official Gkeyll repo/docs gkeyll.rtfd.io)
- The exact public 1x2v sheath example (file name, expected output) was **not verified**; the Gkeyll gyrokinetic API changed in 2023-2025, so
  budget ~1-2 days to build and reproduce a published case.

## Cost estimate
- 1x2v: 50-150 runs (source x connection length x collisionality), each 0.1-0.5 GPU-h -> **<50 GPU-h**. A 3x2v/3x3v spot check could cost 10-100 GPU-h each.

## Pre-registration needed
Fluid closure formula and its inputs (taken from the same kinetic run's upstream n, T); error metric = |q_closure - q_kinetic|/q_kinetic at the
sheath entrance; balance closure tolerance (e.g. <1% of injected power); held-out (source, L∥, ν*) points.

## LLM-evaluability
High for the stated numbers. The "correction formula" part is gradable by held-out error.

## Verdict
Cheap and well posed, but a different code and community than GX. Keep it as a separate repo/project if the user wants an edge/SOL line of work.
