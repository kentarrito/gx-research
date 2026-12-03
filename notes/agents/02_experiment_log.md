# Experiment log (newest at the bottom)

Setup for all runs below: Vast RTX 3090, CUDA 12.4, GX `3865a537`, Cyclone base case (CBC) = Miller circular geometry, q=1.4, shat=0.8,
R/a=2.77778, rho_c=0.5, a/Ln=0.8, adiabatic electrons (Boltzmann, tau_fac=1), no collisions, hypercollisions on, beta=0.
Units: time in a/v_ti, ky in 1/rho_i, gamma/omega in v_ti/a, Q in Q_GB with L_ref=a. Scripts in `../../scripts/`, summaries in `../../results/`.

## 2026-12-01 E1 — linear CBC benchmark (validation of the build)
- Input: `benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in` (a/LT=2.49, 16 ky, nhermite=48, nlaguerre=16, t_max=150, rk4 adaptive dt).
- Runtime 5.0 min, 0.0073 s/step, 412 output times.
- gamma_max = **0.1431 at ky=0.40**, omega = 0.3067 (reference output: 0.14312 / 0.30669).
- Max rel diff vs reference: omega 2.2e-4; gamma 3.5e-4 for all ky except ky=0.05 (3.5e-3) -> `check.py` says FAILS (see gotcha 3). Build considered valid.
- Plot `results/cbc_benchmark.png`.

## 2026-12-01 E2 — linear ITG drive scan
- Same input, `tprim` (a/LT) in {0.8, 1.2, 1.6, 2.0, 2.49, 3.0}, fields/moments output off, 3 runs concurrently (11.5-15 min each, 0.020-0.023 s/step).
- Results (gamma from Phi2_kyt log-fit over last 30% of times):

| a/LT | R/LT | gamma_max | ky at max | omega at max |
|---|---|---|---|---|
| 0.8 | 2.22 | stable | - | - |
| 1.2 | 3.33 | stable | - | - |
| 1.6 | 4.44 | 0.0518 | 0.35 | 0.2055 |
| 2.0 | 5.56 | 0.0970 | 0.40 | 0.2688 |
| 2.49 | 6.92 | 0.1431 | 0.40 | 0.3067 |
| 3.0 | 8.33 | 0.1921 | 0.45 | 0.3946 |

- Interpretation: above threshold gamma_max grows ~linearly in R/LT (slope ~0.04). The critical gradient for this setup lies between R/LT=3.3 and 4.4
  (not bracketed further; the often-quoted CBC linear threshold with R/Ln~2.2 is ~4 -> consistent but we did not run a/LT between 1.2 and 1.6).
- The stable cases' "gamma" in the GX omega diagnostic was noise (gotcha 2); first analysis (`omega_kxkyt`) wrongly showed R/LT=2.2 with gamma 0.088
  and R/LT=3.3 with 0.010; fixed by the Phi2-based fit. Data `results/tprim_scan_summary.json`, plot `results/tprim_scan.png`.

## 2026-12-01 E3 — nonlinear CBC (ITG turbulence)
- Input: `benchmarks/nonlinear/cyclone/cyclone_miller_adiabatic_electrons.in` unchanged (nx=192, ny=64, ntheta=24, nhermite=8, nlaguerre=4, y0=28.2,
  rk3, cfl=0.9, hyperdiffusion D=0.05 p=2, t_max=400, a/LT=2.49). Alone on the GPU: 6.9 min, 15518 steps, 0.0268 s/step (~2 GB GPU memory).
- Time trace: Q_i ~ 0 until t~40, burst peak Q_i ~ 19 at t~55, relaxes to ~4.5, then slowly rises to a statistically steady ~7-8 by t~200.
- **<Q_i>/Q_GB = 7.62** averaged over t=200-400 (79 output points); std of the trace 0.56; block-average error 0.12 (5 blocks; underestimates
  uncertainty because the signal is correlated over ~tens of time units; honest error is probably 0.2-0.5). GX's `heat_flux.py` (average of 2nd half) gives the same.
- Heat-flux spectrum peaks at ky~0.18 (linear gamma peak 0.40): nonlinear downshift; Phi^2(ky) also peaks near 0.18.
- Caveat: this is GX's low-resolution regression case (8x4 velocity moments, `y0` box only 1/ky_min=28.2 rho). Not a converged flux; do not quote as a physics result
  without a convergence scan (nhermite/nlaguerre, nx/ny, box size, t_max). No literature reference value was fetched, so no quantitative comparison was made.
- Data `results/nl_summary.json`, plot `results/nl_cyclone.png`. Raw `.out.nc` (25 MB) + restart stay on the (ephemeral) instance.

## Cost / time (Vast)
~1.5 h of instance time at ~$0.20/h for E1-E3 incl. setup (~$0.30). Instance (label `kentarrito-gx`) was destroyed on 2026-12-02; `.env.ec2` has no `VAST_GX_INSTANCE_ID`, find instances by label via `GET /api/v1/instances/`.

## Agent-loop infrastructure checks (2026-12-02, GX `3865a537`, Vast RTX 3090)
Not physics, but they validate the automated pipeline (`agentloop/`, `notes/agent_structure.md` §8).
- Check 1 (host A): apt fix OK, GX built, **Cyclone linear benchmark failed in 2 s at `ncclCommInitRank`** (gotcha 10). Reranker pod booted in ~33 min and scored a test request.
- Check 2 (host B, 0.139-0.206 USD/h): Cyclone linear benchmark (fields/moments off) **300 s GPU, gamma_max = 0.14312 at ky rho_i = 0.400**, 412 output times, verifier all checks passed. Matches the 12-01 result (0.143 at 0.40). Check-1+2 total spend 0.17 USD (GPU) + the reranker pod.
- **Cyclone full spectrum vs GX's reference output** (recomputed 2026-12-03 from the check-2 verifier output and `benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons_correct.out.nc`, same Phi2_kyt last-30 % fit applied to both): rel. diff <= 3e-4 for ky 0.10-0.75, 3.4e-3 at ky 0.05 (the slowest mode; the two files have 412 vs 210 output times, so the windows differ, as on 12-01). The build check inside the real day (another host, 0.232 USD/h) gave gamma_max = 0.14311637347747339, identical to all printed digits to check 2: GX linear output is bit-reproducible across 3090 hosts at this commit. Frequencies were not compared (verifier stores gamma only).
- First real agent day (2 loops) produced no GX run (apt failure, then the loop repeated on the dead GPU); lessons in `kentarrito.md`.

## E4/E5 — W7-X linear ITG, parallel BC and tube length (agent loop, 2026-12-02; experiments E20261202-03 and -04)
Run by the automated agent loop (`agentloop/`, GLM-5.3 Flash agents), GX `3865a537`, one Vast RTX 3090, adiabatic electrons, linear. Records:
`results/agent_loop/experiments/E20261202-0{3,4}.json` (plans, review with citations, jobs, verifier output incl. gamma(ky), verdict). Raw `.out.nc` was destroyed with the instance.
Base input: `benchmarks/linear/ITG_w7x/itg_w7x_adiabatic_electrons.in` (VMEC `wout_w7x.nc`, `ntheta=256, nkx=1, nky=28, y0=10, nhermite=16, nlaguerre=8, tprim=3.0, fprim=1.0`, shipped `npol=6`), `t_max=150`, fields/moments off. Each run ~215 s on the 3090 (1341 GPU-s for the 7 jobs of E20261202-04).
- **E20261202-03** (BC at npol=6): gamma_max = 0.2447 at ky=1.6 for linked, exact periodic, continuous drifts and fix aspect (identical to 3 digits). Recomputed by us from the stored single-window gamma(ky): max |gamma_BC - gamma_linked|/gamma_linked over ky with gamma_linked > 0.3 gamma_max: exact periodic 4.9 % (ky 0.8), continuous drifts 0.74 %, fix aspect 0.52 % (agents, 3-window fit: 5.0 / 0.78 / 0.52). The auditor found exact periodic is fit-window dependent (single window 10.6 % at ky=0.8). Verdict "supported" against the pre-registered rule "at least one VMEC BC within 10 %": a weak rule (any of three passing).
- **E20261202-04** (npol 2,4,6,8 linked; continuous drifts at 4 and 8): gamma_max 0.2442 / 0.2445 / 0.2447 / 0.2450 (npol 2/4/6/8, all at ky=1.6): length-insensitive. gamma(ky) at ky 0.3-0.9 (the band edge) differs from npol=8 by up to 13 % (npol 4), 11 % (npol 6, ky 0.7), 46 % (npol 2, ky 0.4) (our recompute 13.2 / 11.2 / 46.5 %); ky >= 1.0 agree to < 0.5 %. Continuous drifts vs linked at npol=8: 1.06 % for ky >= 0.3. ky 0.1-0.2 are marginal (gamma ~ 0.00-0.005) and excluded by the pre-registered eligibility rule. Verdict "inconclusive" (BC half met, length half failed).
- **Interpretation / caveats**: (1) the E04 "length" scan held `ntheta=256` fixed, so dz changed 4x across the scan: length and parallel resolution are confounded, and the npol=8 "reference" is coarser per unit length than npol=6; "npol=6 is not length-converged" is NOT established. Rerun with `ntheta` proportional to `npol` before quoting it (gotcha 13). (2) `nkx=1`: no kx coupling, so the BC comparison is about where the tube is cut (gotcha 14), not about twist-and-shift linking. (3) Only W7-X, one flux tube (alpha=0, torflux 0.64), linear growth rates, single-window gamma fit over the last 30 % of t_max=150; no check of nhermite/nlaguerre/ky resolution. (4) The shear is already low (shat = -0.105), so this is a low-shear case, but linear gamma at ky >= 1 is insensitive to everything varied here.
- Cost: 0.50 USD GPU (incl. one host that never became ready and was replaced) + 0.51 USD for the reranker pod's GPU time (not counted in the cap by rule) + 0.46 USD LLM tokens; 87 min wall (reranker boot 10 min, one retry of the GX host 15 min, jobs ~30 min).

