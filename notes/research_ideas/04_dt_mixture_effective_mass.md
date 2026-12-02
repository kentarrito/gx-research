# 04 D-T mixture vs a single ion of average mass

**Proposal (summary):** electrostatic ITG with D and T as separate species, scan the T fraction; adiabatic electrons first; compare
(a) interpolation between pure D and pure T, (b) one ion of average mass, (c) two-ion D-T; same physical n, T, B, gradients; check
representative cases with kinetic electrons. Success: a systematic deviation from the average-mass model beyond numerical/statistical error
with a predictive rule, **or** (if deviations are small) the region where the error is ≤10%, validated on independent points.

| Criterion | Assessment |
|---|---|
| Cost | ~50-100 A100-h (~$50-100); adiabatic part only ~15-25 A100-h |
| Task/goal clear? | Yes; both outcomes (deviation / no deviation) are defined |
| LLM can grade? | Yes |
| Open question? | **Mostly answered** for total fluxes; the likely outcome is a null result |
| Can GX do it? | Yes (any number of kinetic ion species, `mass`, `z`, `dens`, `temp`, `tprim`, `fprim`) |

## Literature
- GENE-Tango JET D-T: single mixed D-T ion (relative mass ≈ 1.265 m_D) vs separate D and T: **no visible difference in total ion
  turbulent fluxes**; appendix compares per-species fluxes. [arXiv 2406.07130](https://arxiv.org/pdf/2406.07130)
- ITER GENE work treats 50-50 D-T as one effective ion: no impact on linear results, assumed valid nonlinearly. [arXiv 2511.03336](https://arxiv.org/html/2511.03336v1)
- CGYRO, D and T as separate species: the D/T **particle-flux asymmetry** follows the single-species flux with a density-weighted average mass;
  per-species particle fluxes differ. [OSTI 1786323](https://www.osti.gov/pages/servlets/purl/1786323)
- JET D-T CGYRO study with separate D, T and kinetic electrons. [Nature Comms 2024](https://www.nature.com/articles/s41467-024-52182-z)
- Isotope physics more broadly: ExB shear / zonal flows and non-adiabatic electrons break gyro-Bohm mass scaling (Garcia et al., Belli et al.).
  [JET L-mode NF](https://iopscience.iop.org/article/10.1088/1741-4326/acea94)

## Physics warning (important for the design)
With **adiabatic electrons, no collisions, no flow shear, one ion species**, the normalized local δf equations contain no mass at all:
Q_i ∝ Q_GB ∝ m^{1/2} exactly. So "pure D vs pure T" differences in the first stage are pure normalization, and option (a) is trivial.
Non-trivial mixture effects in that model only come from the two ion species having different thermal speeds in the same turbulence.
Mass enters non-trivially once kinetic electrons (√(m_i/m_e)), collisions (ν*) or ExB shear are added — exactly where the literature
already finds isotope effects. The adiabatic stage is therefore expected to show ≤ few % deviation.

## Cost estimate
- Adiabatic e, 2 ion species: ~2x single-species cost ≈ 0.2-0.3 A100-h per nonlinear CBC run.
  T fraction {0, .25, .5, .75, 1} x 3 models x 3 gradients x ~1.5 (stats) ≈ 60 runs ≈ **15-25 A100-h**.
- Kinetic electrons (3 species): 3-5 points x ~15 A100-h ≈ **45-75 A100-h**.
- **Total ~$50-100.**

## Pre-registration needed
- Precisely which quantities are held fixed (physical n_e, T, B, a/LT, a/Ln; Q in physical units, not each run's own gyro-Bohm unit).
- Statistical threshold: deviation is "real" if > 2σ of block-averaged Q *and* > discretization error from one resolution doubling.
- Held-out points (e.g. a different a/LT and ŝ) for the 10% validity range.

## LLM-evaluability
High: ratios of fluxes with error bars. Pitfall: normalization mistakes (v_ti, ρ_i depend on the reference mass) can create fake isotope effects
— the grader should check that pure-D and pure-T runs reproduce the exact m^{1/2} scaling in the adiabatic, collisionless case (a built-in unit test).

## Open?
Mostly answered for total heat/particle flux in standard regimes. Remaining open niche: per-species heat flux partition and conditions with
strong ExB shear or TEM, where GX lacks flow shear (not in the Inputs docs) and TEM accuracy is weaker. Low publication value as proposed;
cheap, so useful as a GX multi-species validation exercise.

## Minimal first step
Adiabatic, collisionless pure D vs pure T vs 50-50 at CBC (5 runs, ~1.5 A100-h); verify the m^{1/2} scaling and the size of the mixture deviation.
