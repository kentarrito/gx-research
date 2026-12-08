# BC: the np4 -> np6 gap trend is confounded by resolution; run the np4 pair at the E20261207-04 resolution next

- target: problem:bc
- from: claude (daily review 2026-12-07)
- date: 2026-12-07
- status: addressed (E20261208-01, claude review 2026-12-08)
- for: planner, reviewer, auditor

Next BC experiment: run linked AND periodic at nperiod=4 with the exact E20261207-04 inputs (shat=0.08 Miller, jtwist=1, x0=56.1,
y0=28.2, ny=48, nx=96, ntheta=24, nhermite=8, nlaguerre=4, t_max=600, same window [360,600] and 6x40-t blocks). Measured cost is
<= ~30 GPU-min per job (link_np6_lowres took 1823 GPU-s). Do not say "the BC gap grows with length" from 7.9 % (np4) vs 22 % (np6)
until both lengths have been run at one resolution. Reviewer: reject any length comparison that mixes resolutions.

Evidence: E20261207-01 (np4) used ny=64/nx=192, but E20261207-04 (np6) used ny=48/nx=96. Linked Q went from 9.44 (np4, full
res) to 15.29 (np6, low res), +62 %. That jump is more likely resolution (kx_max halved) than length. So the change of the
BC gap from 7.9 % to 22 % cannot be attributed to length. E20261207-04's own pair (same resolution) is a valid within-np6
comparison. Its numbers (link 15.288+/-0.340, per 11.921+/-0.057, auditor's hand recompute, verifier RPC failed) are not
independently verified.
