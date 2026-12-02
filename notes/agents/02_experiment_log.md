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
- First real agent day (2 loops) produced no GX run (apt failure, then the loop repeated on the dead GPU); lessons in `kentarrito.md`.

