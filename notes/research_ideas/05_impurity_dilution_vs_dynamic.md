# 05 Impurity (boron) turbulence suppression: dilution vs dynamic response

**Proposal (summary):** main ions + electrons + boron, local tokamak; scan impurity concentration and temperature gradient; compare dynamic
finite-concentration impurity runs with a dilution-only control; at representative points scan the impurity density gradient to find the
zero-impurity-flux gradient (peaking factor). Success: quantify the part of the Q reduction not explained by dilution, relate it to inward
impurity transport, and give the concentration range where the trace-impurity approximation holds/breaks. Proposed code: CGYRO.

| Criterion | Assessment |
|---|---|
| Cost | GX adiabatic e: ~20-40 A100-h (~$30); GX/CGYRO kinetic e: ~400-700 A100-h (~$400-700) |
| Task/goal clear? | Partly. "Dilution-only control" must be defined exactly; it is not unique |
| LLM can grade? | Numbers yes (flux decomposition, zero-flux gradient); the "relation" part needs a fixed metric |
| Open question? | Partly. A 2025 stellarator paper decomposes the growth-rate change into dilution + impurity density gradient + impurity temperature gradient terms |
| Can GX do it? | Yes: 3 kinetic species (`z=5`, `mass≈10.8` for B), or 2 ions + Boltzmann electrons. CGYRO not required |

## Literature
- 2025 stellarator ITG + impurities (analytic dispersion relation + gyrokinetics): Δγ = dilution term + impurity density-gradient term +
  impurity temperature-gradient term; strong correlation of the analytic Δγ with nonlinear ΔQ. [arXiv 2510.19690](https://arxiv.org/html/2510.19690v1)
- stella, W7-X: impurities raise or lower ion heat loss depending on the sign of their density gradient; an **optimal concentration** minimizing
  χ_i is universal in the reduction case (cited in the same paper).
- DIII-D carbon (linear + nonlinear): for ITG, dilution dominates but the impurity's own effect is comparable; nonlinear reduction > linear. [arXiv 1210.3001](https://arxiv.org/pdf/1210.3001)
- XGC1 full-f: carbon self-organizes into an inward-peaked profile and reduces ion transport. [OSTI 1366563](https://www.osti.gov/biblio/1366563)
- Zero-flux impurity gradient (peaking factor) from quasilinear/nonlinear gyrokinetics is a classic topic (Angioni et al.); boron specifically is
  topical because of boron powder injection (DIII-D, AUG, W7-X, KSTAR) but tokamak nonlinear boron studies seem fewer.

Novel part: a clean nonlinear decomposition "dilution vs dynamic" for boron in a tokamak at finite concentration with the trace-limit breakdown.
Moderately open; the stellarator analysis above is the closest prior art and should be the comparison baseline.

## Design issues
- **Dilution-only control:** options (i) remove the impurity, lower n_i = 1 - Z c_Z and keep quasineutrality via the adiabatic/kinetic electron
  response; (ii) keep the impurity but with zero gradients (a/Ln_Z = a/LT_Z = 0); (iii) keep it as a trace species. They give different
  "dynamic" remainders. Pick one (or report all three) before running. In GX only one Boltzmann species type is allowed, so option (i) must
  be done by dropping the species and adjusting `dens`.
- Impurity particle flux with **adiabatic electrons** is fine for the impurity (main-ion flux is not), so the zero-flux gradient can be done cheaply first.
- Neoclassical impurity transport is excluded; conclusions are turbulence-only (proposal already says so).

## Cost estimate
- Adiabatic e, 2 ions (D + B): ~0.2-0.3 A100-h per nonlinear run. Concentration {0, 0.5, 1, 2, 3}% x a/LT {2.0, 2.5, 3.0} x {dynamic, dilution}
  + 5 impurity-gradient points ≈ 35 runs x 1.5 ≈ **15-30 A100-h**.
- Kinetic electrons (3 species, ~1.5x the 2-species kinetic cost ≈ 15-20 A100-h/run): 20-35 runs ≈ **300-700 A100-h**.
- CGYRO instead of GX: needs NVHPC build; per-run cost unknown on our GPUs (CGYRO's big benchmark nl03 needs ~560 GB GPU memory, but small local
  cases fit on 1 node). Do not plan CGYRO before a timing test.

## LLM-evaluability
Q(dynamic)/Q(dilution) with error bars, zero-crossing of Γ_Z vs a/Ln_Z (interpolated with uncertainty), concentration where trace and
finite-c runs differ by >10%: all scriptable. "Relation between heat-flux reduction and inward impurity transport" must be turned into
e.g. a correlation between ΔQ and the peaking factor across the scan.

## Minimal first step
Adiabatic-electron GX: D + B at c=0, 1, 3% vs dilution control at CBC (6 runs, ~2 A100-h), plus 4 impurity-gradient runs for Γ_Z=0.
