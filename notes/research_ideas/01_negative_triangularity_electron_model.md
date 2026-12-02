# 01 Negative triangularity: does the benefit survive a change of electron model?

**Proposal (summary):** GX local Miller equilibria, scan triangularity δ and magnetic shear ŝ, nonlinear ITG heat flux with adiabatic
electrons; re-run improvement/reversal/boundary points with kinetic electrons (key points cross-checked with CGYRO). Success: a region
where δ<0 lowers Q by ≥20%, or a region where switching the electron model removes/reverses the gain, from converged nonlinear runs,
plus an applicability rule that holds at independent check points and a physical explanation.

| Criterion | Assessment |
|---|---|
| Cost | ~150-250 A100-h (~$150-300), 1-3 weeks calendar on 1-2 GPUs |
| Task/goal clear? | Mostly. Needs a fixed equilibrium-variation rule and fixed grids (below). "Physical explanation" is open-ended. |
| LLM can grade? | Quantitative part yes; explanation part only via named diagnostics |
| Open question? | Partly. δ x ŝ has been done with GENE; the *electron-model dependence* angle is narrower but not systematically published |
| Can GX do it? | Yes: Miller `tri`, `tripri`, `shat`, `akappa`, ...; kinetic electrons; Dougherty collisions |

## Literature (what is already known)
- **Merlo 2023, JPP 89 905890104** (GENE local, ITG- and TEM-dominated): δ<0 reduces fluxes when ŝ>1 but **not** when shear is reduced.
  This is most of the proposed 2D map already. [Cambridge abstract](https://www.cambridge.org/core/journals/journal-of-plasma-physics/article/abs/interplay-between-magnetic-shear-and-triangularity-in-ion-temperature-gradient-and-trapped-electron-mode-dominated-plasmas/964B76A808D49FE61BB385ED8D74461F)
- Singh et al. 2024 (GENE, **adiabatic** electrons, ITG): NT lowers linear growth (smaller eigenmode-averaged drift, wider negative local
  shear at the outboard midplane) and nonlinear Q (shorter radial correlation, longer correlation time). [eScholarship](https://escholarship.org/uc/item/00g3910k)
- Non-uniform-shear flux-tube study: **kinetic electrons were needed** to capture the PT/NT transport difference. [arXiv 2208.11984](https://arxiv.org/pdf/2208.11984)
- Balestri et al. 2024 PPCF 66 075012: at tight aspect ratio NT becomes *detrimental* in TEM regimes, stays beneficial for ITG. [arXiv 2403.14239](https://arxiv.org/html/2403.14239v2)
- Pueschel et al. 2025: in spherical tokamaks *lower* shear preserves the NT benefit (micro-tearing context) — partly opposite to Merlo. [arXiv 2507.20244](https://arxiv.org/html/2507.20244v1)
- DEMO-geometry GENE with kinetic electrons: the most robust NT effect is the reduced *electron* heat flux. [EUROfusion slides](https://indico.euro-fusion.org/event/385/attachments/365/727/NTT_DEMO.pdf)

So: "NT helps, depends on shear, kinetic electrons matter" is known. What is not clearly published: a map of *where the adiabatic-electron
answer gives the wrong sign/size* vs kinetic electrons, i.e. when the cheap model may be used for NT design scans. That is the defensible novelty.

## GX feasibility and caveats
- Miller inputs exist (`tri`, `tripri`, `akappa`, `akappri`, `shift`, `shat`, `qinp`, `rhoc`, `Rmaj`, `betaprim`).
- GX paper: kinetic-electron ITG agrees well with stella/GS2, **TEM branch agreement is worse** (Dougherty collisions). TEM-dominated points
  are exactly where electron-model effects appear, so cross-checking 2-3 points with another code (CGYRO/GS2/stella) is not optional for a paper.
  CGYRO on GPU needs the NVIDIA HPC SDK build (separate setup cost, ~1 day).
- Equilibrium consistency: changing δ at fixed ŝ requires a rule for `tripri`, `shift`, κ and q. Merlo-style choice: keep all others fixed, `tripri`
  from a consistent Miller profile (e.g. `tripri = δ/r` scaling). Must be written down before running.

## Cost estimate
- Linear pre-scan δ ∈ {-0.6,-0.4,-0.2,0,0.2,0.4,0.6} x ŝ ∈ {0.2,0.5,0.8,1.2,1.6,2.0} (42 points, adiabatic + kinetic): <10 GPU-h.
- Nonlinear adiabatic: ~25-42 points x 0.1-0.2 A100-h x 1.5 (convergence/stats) ≈ **10-15 A100-h**.
- Nonlinear kinetic electrons: 8-12 points x ~10-15 A100-h ≈ **100-180 A100-h**; Nm convergence on 2 points +20-40 A100-h.
- Optional CGYRO cross-check 2-3 points: unknown, plausibly 50-100 GPU-h + setup.
- **Total ~150-250 A100-h ≈ $150-300.** Most of it is the kinetic-electron set; adiabatic-only part is ~$20.

## Is the task/goal clear? Needed pre-registration
1. Baseline: CBC-like (q=1.4, R/a=2.78, a/LT, a/Ln fixed) and the δ-variation rule (what moves with δ).
2. "Converged": Q changes <10% when (nx,ny) and (Nm,Nl) are doubled on a sample of points; t_max long enough that block-averaged error <5%.
3. Success = |Q(δ<0)/Q(δ>0) - 1| ≥ 0.2 with non-overlapping 2σ bars, **or** sign flip of ΔQ between electron models, at ≥1 point;
   plus a rule (e.g. "adiabatic model valid if ŝ>x and TEM fraction <y") that predicts 3 held-out points correctly.
4. Replace "physical explanation" with named diagnostics: eigenmode-averaged drift, local shear at θ=0, radial correlation length, zonal/non-zonal energy ratio.

## LLM-evaluability
Flux ratios, error bars, held-out prediction accuracy: fully scriptable. Whether the explanation is *correct* is not; grade only that the
named diagnostics move consistently with Q (correlation sign), not the narrative.

## Open?
Partly. The headline (NT & shear) is published; the electron-model-validity map is an incremental but useful contribution. Novelty must be
re-checked against 2025-2026 GENE/CGYRO NT papers before writing.

## Minimal first step
Adiabatic linear + nonlinear δ x ŝ map at CBC (~$20), compare with Merlo's trend. Only then measure the kinetic-electron cost on our GPU with one point.
