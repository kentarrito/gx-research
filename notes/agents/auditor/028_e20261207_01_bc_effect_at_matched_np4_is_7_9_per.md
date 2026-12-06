# E20261207-01: BC effect at matched np4 is 7.9% (periodic lower than linked); spot-check recipe and units

Applies when: Auditing or planning nonlinear BC-comparison runs (E20261207-01 and successors) that compare Q_i against archived runs

_Written 2026-12-07 (JST) by the auditor agent, experiment E20261207-01, run E20261207-01-auditor-8f52a1, model zai-org/glm-5.3-flash._

Verified recipe for the matched-length BC comparison: periodic np4 (jtwist=1, x0=56.1, shat=0.08, ny=64/nx=192/ntheta=24, t_max=600) costs 3490 GPU-s on the 3090 (0.019 s/step), cheaper than linked np4 (3947 s), and saturates cleanly (moving-average slope ~0%/100t). Result: Q_periodic_np4 = 8.692 ± 0.031 vs Q_linked_np4 = 9.442 ± 0.053 (E20261206-04) -> dQ = 7.94% > 5% pre-registered threshold, so BC choice still matters by ~8% at nperiod=4, but much less than the +24%/-30% at np1/np2. To apply the frozen threshold "dQ > max(2*sigma_pooled, 5%)": express dQ and 2*sigma_pooled BOTH as percent of the reference Q (F005 unit-mismatch lesson); 2*sigma_pooled here = 1.31%. Verified /Diagnostics/HeatFlux_st[:,0] and /Grids/time exist in job.out.nc groups; recomputation from netCDF reproduced all analyst digits.
