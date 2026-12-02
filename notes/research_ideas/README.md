# Research ideas: feasibility review (2026-12-02)

Ten GPU-sized gyrokinetic research ideas (proposed in Japanese by another assistant; the full prompt is in `../kentarrito.md`, Dec 2),
checked against the literature and the GX docs/paper. Each idea has one file here. Each file covers: what is already published, whether
GX (or another code) can do it, the cost in GPU-hours and USD, whether the task and goal are well defined, whether an LLM can grade the
result automatically, and whether the question is still open.

## Summary

| # | Idea | Code | GPU cost (planning) | Task/goal clear? | LLM can grade? | Still open? | Verdict |
|---|---|---|---|---|---|---|---|
| [01](01_negative_triangularity_electron_model.md) | Negative triangularity x shear, adiabatic vs kinetic electrons | GX (+CGYRO) | ~150-250 A100-h, ~$150-300 | mostly; the "physical explanation" part is vague | numbers yes, explanation no | **partly**: Merlo 2023 already did δ x shear with GENE | good first physics project; narrow novelty |
| [02](02_robust_stellarator_few_dof.md) | Robust stellarator shape with 2-4 boundary coefficients | GX + VMEC/DESC | ~100-200 A100-h, ~$100-250 | after fixing the constraint list | yes, if held-out set and constraints are fixed in advance | **weakly**: Kim 2024 already did multi-α GX optimization | do after 03/10 |
| [03](03_low_shear_boundary_conditions.md) | Pick the cheapest accurate parallel BC at low shear | GX only | ~100-200 A100-h, ~$100-250 | **yes** | **yes** (error vs reference, GPU time) | **yes, modestly** (methods/verification paper) | **start here** |
| [04](04_dt_mixture_effective_mass.md) | D-T mixture vs single effective-mass ion | GX (+CGYRO) | ~50-100 A100-h, ~$50-100 | yes | yes | **mostly answered**: total fluxes agree (GENE, CGYRO); likely a null result | cheap but low payoff |
| [05](05_impurity_dilution_vs_dynamic.md) | Impurity (boron) suppression: dilution vs dynamic | CGYRO proposed; GX can | adiabatic e: ~30 A100-h; kinetic e: ~400-700 A100-h | needs a precise "dilution-only" control | numbers yes | **partly**: 2025 stellarator paper decomposes the same terms | medium priority |
| [06](06_fast_ion_dilution_vs_resonance.md) | Fast-ion ITG suppression: optimum T_f vs gradient | GX or CGYRO | ~50-150 A100-h, ~$50-150 | yes | numbers yes, "mechanism" partly | **mostly answered** (Di Siena 2018-2021) | low priority |
| [07](07_dbpar_omission_beta_range.md) | When can δB∥ be dropped? | GX (fapar/fbpar) | ~300-800 A100-h, ~$300-800, risky | yes | yes, if runs saturate | **partly** (STEP work, Joiner 2010) | expensive; later |
| [08](08_collision_model_ranking.md) | Simplified collisions flip configuration ranking? | **CGYRO only** (GX has only Dougherty) | ~1000-3000 GPU-h | yes | yes | **open** (ranking angle) | out of scope for a GX repo / budget |
| [09](09_gkeyll_sheath_closure.md) | Open field lines: kinetic sheath vs fluid closure | **Gkeyll only** | <50 GPU-h, <$50 (cheap) | needs a fixed closure formula | yes | **partly** (kinetic SHTC corrections known) | separate project; not GX |
| [10](10_budgeted_multifidelity_search.md) | Fixed-budget multi-fidelity BO vs BO vs random | GX + Python | ~150-400 A100-h, ~$150-400 (scalable down) | **yes** | **yes** (best fit for automated grading) | **modestly** (Kim 2024 asks for BO; PORTALS uses MF-BO for profiles) | **second** |

Recommended order (GX-only, cheap, auto-gradable first): **03 -> 10 -> 01**, then 04 or 06 as cheap side studies; 02/05/07 once
kinetic-electron cost on our GPUs is measured; 08 and 09 need other codes and should be separate projects.

## Cost basis used in every file (read this before trusting a number)

Measured by us (GX `3865a537`, Vast RTX 3090, see `../agents/02_experiment_log.md`):
- Linear CBC, 16 ky, (Nm,Nl)=(48,16), t=150: 5.0 min. Nonlinear CBC adiabatic e, nx=192 ny=64 nz=24, (Nm,Nl)=(8,4), t=400: 6.9 min, 0.0268 s/step.

From the GX paper (Mandell et al. 2024 JPP, arXiv 2209.06731, NVIDIA A100, Tables 1-2, Sec. 6.2):
- Nonlinear CBC adiabatic e, same grid, (Nl,Nm)=(4,8), t=1000: **5.5 min on 1 A100** (0.014 s/step). (4,6) is already converged: 3.5 min.
- Nonlinear CBC **kinetic electrons**, real mass ratio, (Nl,Nm)=(4,16) (within 15% of converged), t=600: **159 min on 4 A100 = ~10.6 A100-h**.
  Paper: kinetic electrons cost **~2 sqrt(m_i/m_e) ≈ 120x** the Boltzmann-electron run; may need more Hermite modes.
- W7-X flux tube, adiabatic e, nonlinear: **28 min on 1 GPU** at (4,8); 90 min on 4 GPUs at (8,16).
- Same step type: our 3090 0.0268 s/step vs A100 0.014 s/step -> **3090 ≈ 0.5x A100 speed** (different GX commits; rough).

From other GX papers: Kim et al. 2024 (GX+DESC optimization) ~3 min per GX evaluation, ~20 h per optimization on one V100;
Landreman et al. 2025 (2x10^5 stellarator ITG runs, nx=ny=64, nz=96, (Nm,Nl)=(8,4), t=800, adiabatic e) **~8 min per run on one A100**,
<28,000 A100-h total.

Vast prices (marketplace snapshots, Nov 2026; they move, check `vastai search offers`): RTX 3090 ~$0.20/h (what we paid), RTX 4090 $0.27-0.50/h,
A100 40/80 GB ~$0.35-1.4/h (median ~$0.84), H100 ~$1.7-1.9/h. **Planning rate used below: $1 per A100-hour** (incl. idle/setup overhead).

Rules of thumb:
- adiabatic-electron nonlinear flux tube: **0.1-0.5 A100-h** per run (tokamak ~0.1, stellarator ~0.15-0.5).
- kinetic-electron nonlinear flux tube: **~10-20 A100-h** per run (more with extra species, EM near KBM, or Nm>16).
- linear scans: minutes per ky set; negligible.
- multiply by ~1.5-2 for convergence checks, failed runs and statistics (the honest uncertainty of a time-averaged Q is ~5-10%).
- GPU memory for kinetic-electron runs on 24 GB consumer cards is **unmeasured**; measure it in the first benchmark before planning.

## What "LLM can grade" means here

A run of an idea is LLM-gradable if success reduces to numbers a script can compute from the `.out.nc` files plus a rule fixed
**before** the runs (thresholds, held-out cases, error bars). Parts like "give the physical explanation" or "show it is not artificial"
are only gradable if they are turned into a named diagnostic (e.g. parallel correlation length, cross-phase) with a pass rule.
Each file lists the pre-registration needed.

## Source quality

Read in full or in large part: the GX paper (arXiv 2209.06731v4, timing tables), the GX docs Inputs + MultiGPU pages, Kim et al. 2024
(arXiv 2310.18842v2), Landreman et al. 2025 (arXiv 2502.11657v2). All other links come from web-search summaries/abstracts (not opened);
treat their numbers as leads and re-read the paper before citing it in writing.

## Corrections to the original proposal (checked)

- W7-X GX timing (28 min 1 GPU / 90 min 4 GPUs) and the Dougherty-collision + weaker TEM agreement caveat are correct (GX paper Sec. 6).
- GX boundary options `exact periodic`, `continuous drifts`, `fix aspect` exist but are **VMEC-geometry only** (GX Inputs docs). They cannot be used with Miller.
- GX multi-GPU splits only over **species and Hermite modes**; NGPU must divide accordingly (GX MultiGPU docs).
- GX has **one** collision model (Dougherty, per-species `vnewk`); idea 08 cannot be done in GX.
- GX input docs list no ExB flow-shear (`g_exb`) option (not found on the Inputs page; unverified in the source).
- Idea 09 is a Gkeyll study, not GX.
