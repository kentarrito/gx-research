# Results summary: all GX experiments so far (as of 2026-12-15)

One-page state of knowledge. Details and numbers: `02_experiment_log.md` (E1-E5, hand runs),
`results/agent_loop/experiments/E*.json` (agent loop), `claude_review/` (daily critique). Update this file when a result changes;
do not append a second summary.

Common setup unless stated: GX `3865a537`, one Vast RTX 3090-class GPU, adiabatic electrons, no collisions, single run per point
(no seeds / ensembles). Error bars are block-SEM over one time window of one run (they underestimate slow drifts).

## 0. Bookkeeping (2026-12-02 .. 12-11)
- 54 agent-loop experiments: 12 supported, 11 refuted, 21 inconclusive, 6 failed, 4 other (rejected / no verdict / unfinished).
- About 13 of the 27 non-verdicts were caused by the harness or infra, not by physics: verifier ssh drop -> early analyst
  (12-07..12-11), daily teardown deleting finished but ungraded output, jobs queued behind running jobs, VMEC path errors,
  dead GPU host (12-02). The other ~10 inconclusives are real (flux not saturated, effect inside the noise).
- Spend: ~25 USD over 10 days (cap 5 USD/day). On days with the reranker up (12-03, 12-09, 12-11) its token-based booking
  (`RERANKER_USD_PER_MTOK=0.10`) took 3.3-3.8 USD and the day ran only 1-2 loops; real pod cost was 0.2-0.8 USD.
  Fixed 2026-12-11: reranker booked at 0.04 USD/M, verifier ssh drops no longer end the wait, job output is harvested to the
  EC2 and can be restored (`gx_restore`, F038). See `notes/agent_structure.md` section 8 caveats.

## 1. Build / validation (solid)
- Linear Cyclone base case: gamma_max = 0.14312 at ky rho_i = 0.40, matches GX reference to <= 3e-4 (ky >= 0.1);
  bit-reproducible across 3090 hosts. Linear critical gradient R/LT between 3.3 and 4.4.
- Nonlinear CBC (benchmark resolution 8x4 Hermite-Laguerre): Q_i = 7.62 on t=200-400. Long runs of the same case later gave
  7.45 (t 600-800), 6.35 (t 1600-2000), 6.65 (t 1600-2200): **window-to-window spread ~10-15 % at shat=0.8**, larger than the
  quoted 2*SEM. Treat any flux difference < ~15 % at shat=0.8 from one run as noise.

## 2. Problem BC: parallel boundary conditions at low shear (idea 03)
Linear (W7-X VMEC, ky 0.3-1.6, gamma from Phi2_kyt):
- Tube length matters only at the band edge ky 0.3-0.9 (ky >= 1.0 agrees to < 0.5 % at any length). Linked BC converges at
  **npol = 10** (d(10 vs 12) = 1.25 %); npol 8 is 3-4.5 % off. dz is not the driver (fixed-length dz change < 0.05 %).
- At npol 10: periodic (0.26 %) and fix aspect (0.55 %) equal linked; **exact periodic is +37 % at ky 0.4**, and that gap is
  length-converged (not an artifact). Fix aspect converges faster (npol 8: 1.4 %); periodic and continuous drifts no faster than linked.
- Low-shear Miller (shat 0.08) linear: all BCs agree at npol 10 (1e-4); linked is converged at npol 8 (0.23 %).

Nonlinear, low-shear Miller (shat 0.08, linked, full benchmark resolution, t 600):
- Q_i keeps rising with length: nperiod 1/2/3/4 = 5.74 / 7.31 / 8.77 / 9.44 (np4 vs np3 still +7.7 %). **Not length-converged at np4.**
- Linked vs periodic at np4: periodic 7.9 % lower (full res). At reduced resolution (ny48/nx96) the gap is 25 % (np4), 22 % (np6),
  36 % (np5, 12-11, graded by hand because the verifier was down): it does **not** close with length. But low-res Q_link
  (18-20) is 2x the full-res value (9.4): low-res Miller runs are far from converged, so treat the low-res gaps as qualitative.

Nonlinear W7-X (ny64/nx96, npol 1, t 1200, window 800-1200): exact periodic 7.35, fix aspect 6.33 (-14 %), periodic 6.46 (-12 %),
continuous drifts 7.65 (+4 %, inside noise), linked 6.50 (-12 %, SEM 2.0 %, E20261212-02, recomputed by claude review 2026-12-12).
**The BC choice changes nonlinear W7-X Q_i by 12-16 %** (first BC effect clearly above noise). Exact periodic vs npol (same window):
npol 1 7.35, npol 2 6.53, npol 3 7.29 (E20261212-01), npol 4 6.00 (E20261213-02): **non-monotonic, odd/even alternating**.
npol 2 is not a window artifact: its t_max 2000 run gives 6.53 / 6.34 / 6.77 on [800,1200] / [1200,1600] / [1600,2000]
(E20261213-01), so window-to-window spread is ~±3.5 %, about 2-3x the 10x40-t block SEM (0.6-1.7 %). So exact periodic Q is not
converged in length by npol 4, and the npol dependence (~18 %) is as large as the BC gaps at npol 1. npol 5 = 5.82 +/- 0.04
(E20261214-01): no parity effect, the ep ladder keeps falling (7.35/6.53/7.29/6.00/5.82).
Tube-length ladders by BC (ntheta = 48*npol, same window; claude review 2026-12-15):
- linked: npol 1 6.50, npol 2 6.43 (E20261215-01), npol 4 6.30-6.33 (E20261215-03, killed run + restart stitched): **flat within ~3 %**,
  the only BC converged in length at this resolution.
- continuous drifts: npol 1 7.65, npol 2 6.46, npol 3 6.91 (E20261214-03): not converged.
- At npol 2 all three agree (linked 6.43, cd 6.46, ep 6.53, within 1.5 %). The npol 1 "BC effect" (12-16 %) is mostly a short-tube
  artifact of ep/cd. Open: whether ep/cd converge to linked at long tubes (ep npol 4-5 is 5-8 % below linked), and the ntheta check of
  linked npol 1 (F061).

## 3. Problem NT: negative triangularity vs shear (idea 01), adiabatic electrons, Miller CBC, delta-variation rule = change tri and tripri=2*tri only
Linear (gamma_max, tri -0.4 vs 0): reduction B = 34 % (shat 0.2), 6 % (0.5), 21 % (0.8), 43 % (1.2), 16 % (1.6, inside error).
NT always lowers gamma, but **non-monotonic in shear**: linear growth does not predict the nonlinear trend below.
Re-run on one setup (E20261214-06, nperiod 2, graded in E20261215-04): r = gamma(NT)/gamma(PT) = 0.936 / 0.791 / 0.568 at shat 0.5 / 0.8 / 1.2.
r(1.6) = 0.83 (E20261215-05) used nperiod 1 and a noisy tri -0.4 run: not comparable yet (claude review 2026-12-15, F060).
At shat 0.5 linear gamma is 6 % lower with NT but nonlinear Q is 13 % higher: the low-shear penalty is nonlinear.

Nonlinear R = Q_i(tri -0.4) / Q_i(tri 0), t 2000-2400, last 400-600 t averaged:

| shat | Q_i PT | Q_i NT | R | status |
|---|---|---|---|---|
| 0.5 | 6.76 ± 0.27 | 7.66 ± 0.37 | **1.133 ± 0.072** | equal windows [2000,3000), t_max 3000 (E20261213-04/-05). R > 1 by ~3.7 sigma: **NT raises Q_i by ~13 % at shat 0.5** (claude review 2026-12-13 recompute; the registry's "consistent with 1" used a mixed SEM/2SEM error ~1.4x too large). Older E20261210-06: 1.08 ± 0.11 |
| 0.8 | 6.85 ± 0.31 | 5.85 ± 0.27 | **0.854 ± 0.055** | equal windows [2000,3000), t_max 3000 (E20261212-03/-04): R < 1 by ~2.7 sigma; registry "inconclusive" only because of a fixed 0.13 margin clause (claude review 2026-12-12). Older t 2200 runs: 0.89-0.98, inside noise |
| 1.2 | 4.79 ± 0.18 | 3.68 ± 0.09 | **0.769 ± 0.034** | equal windows [2000,3000), t_max 3000 (E20261214-04/-05), R < 1 decisively. Older unequal-window value 0.70 (E20261210-05) |
| 0.65 | 6.91 ± 0.35 | - | - | PT arm only (E20261215-04); NT arm next (F060) |
| 1.6 | 2.79 ± 0.08 | 2.05 ± 0.06 | **0.74** | analyst: supported; **not audited** (12-11 budget stop, E20261211-02). Claude review 12-11: R < 1 is clear, but its "R <= 0.75" rule is inside the error bar (F040) |

- Reading: **NT reduces ITG heat flux by ~15 % at shat 0.8 and ~25-30 % at shat >= 1.2, and raises it by ~13 % at shat 0.5**
  (R(0.5) and R(0.8) differ by ~0.28, far outside the combined error). Qualitatively the Merlo 2023 (GENE) trend of a benefit
  that switches on with shear; the R > 1 at low shear is the new part. This is the strongest result so far.
- Caveats before quoting: one run per point, nperiod 1, benchmark resolution (8x4 velocity, ny64), adiabatic electrons,
  PT/NT windows not always identical (shat 1.6 is still on older, unequal windows; 0.5, 0.8 and 1.2 are on [2000,3000)),
  no resolution or seed check.

## 4. Things learned about GX and the workflow (see `03_gx_gotchas.md`)
- Use Phi2_kyt, never omega_kxkyt, for gamma. GX silently resets jtwist when inconsistent with x0 (set x0, omit jtwist).
  vmec_file must be absolute. GX exits 0 when the geometry helper fails.
- Nonlinear saturation at low shear / NT needs t >= 2000 (t 400-800 windows gave false 15-27 % effects).
- Cost on a 3090: Cyclone NL t 2000 ~40-60 GPU-min; W7-X ny64/nx96 ~0.03 s/step (t 1200 ~10 min at npol 1, ~20 min npol 2,
  ~45 min npol 4).
