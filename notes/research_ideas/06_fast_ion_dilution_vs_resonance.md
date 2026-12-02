# 06 Small fraction of fast ions: where is ITG suppression strongest?

**Proposal (summary):** add a hot isotropic Maxwellian minority ion species; scan its temperature T_f and the background temperature gradient;
electrostatic or low β; compare dynamic fast-ion runs with a dilution-only control; separate thermal-ion, electron and fast-ion heat fluxes;
relate linear growth rates to nonlinear transport. Success: a reduction region not explained by dilution, a predictive rule for how the optimal
T_f moves with the gradient, mechanism support from velocity-space energy exchange, fast-ion losses reported.

| Criterion | Assessment |
|---|---|
| Cost | ~50-150 A100-h (~$50-150) with adiabatic electrons |
| Task/goal clear? | Yes for the flux part; "velocity-space energy exchange diagnostic" may not exist in GX output |
| LLM can grade? | Flux part yes; mechanism part partly |
| Open question? | **Mostly answered**: Di Siena et al. 2018-2021 found the resonance, its optimal T_f window and gradient conditions |
| Can GX do it? | Yes in principle (extra ion species with high `temp`); resolution for a hot species in a Hermite-Laguerre basis is an open risk |

## Literature
- Di Siena et al. (GENE, 2018 NF and follow-ups): **electrostatic wave-particle resonance** between fast-ion magnetic drift and ITG frequency;
  depends strongly on T_f and its gradient; an extra condition on fast-ion log-gradients is needed; optimum depends on fast-ion mass.
  [arXiv 1712.03587](https://arxiv.org/pdf/1712.03587v1), [IAEA 2021 slides](https://conferences.iaea.org/event/214/contributions/17063/attachments/10100/14222/DiSiena_IAEA_2021_final.pdf)
- Sweet spot examples: T_f/T_e < 7 for one case, ~20 for ³He, shifts with k_y; W7-X: optimum T_f/T_e ≈ 10. [W7-X, arXiv 2003.00288](https://arxiv.org/pdf/2003.00288)
- Global GENE (AUG): fast-ion-induced transport barrier when T_f/T_e is tuned. [arXiv 2110.09444](https://pdf.arxiv.org/pdf/2110.09444)
- Electromagnetic (nonlinear) fast-ion stabilization: Citrin et al. 2013 PRL (excluded here by the low-β restriction).
- 2026 analytic work: ITG onset improves monotonically with fast-ion fraction, non-monotonic in T_f/T_i. [arXiv 2605.21953](https://arxiv.org/html/2605.21953)

So the exact proposed questions (optimal T_f, dependence on gradients, dilution vs resonance) are already studied in the electrostatic limit.
Remaining niche: a compact predictive rule (e.g. optimum where ⟨ω_d,f⟩ ≈ ω_ITG at the flux-carrying k_y, not the linear peak) validated nonlinearly.

## GX feasibility risks
- Hot species: v_tf/v_ti = √(T_f m_i/(T_i m_f)) ≈ 3-5 for T_f/T_i = 10-30 -> parallel CFL step 3-5x smaller; magnetic drift ∝ T_f large.
- The resonance lives in a narrow velocity region; a coarse (Nm,Nl)=(8,4) basis may smear it. Needs a convergence check in Nm, Nl for the
  fast species (GX docs: Nm and Nl are global, not per species -> the whole run gets more expensive).
- Per-species energy-transfer diagnostics: not seen in the GX Inputs docs (only fluxes, free energy). The mechanism check may need a custom
  post-processing of moments or a GX patch.

## Cost estimate
- Adiabatic e, thermal + fast ion: ~3-5x CBC cost from the CFL alone, ≈ 0.3-0.8 A100-h per run.
- T_f/T_e {3, 5, 10, 20, 30} x a/LT {2, 2.5, 3} x {dynamic, dilution} = 30 runs, + resolution checks ≈ **40-100 A100-h**.
- Linear scans (cheap) for the rule: <5 A100-h. Total **~$50-150**.

## LLM-evaluability
Q_thermal(dynamic)/Q_thermal(dilution) vs T_f with error bars and the location of the minimum vs a/LT: scriptable. Mechanism: gradable only if
reduced to "the minimum lies where the computed resonance condition holds within x%".

## Open?
Mostly answered; incremental. Worth doing only as a GX capability test (hot-species resolution) or if tied to a specific device scenario.
