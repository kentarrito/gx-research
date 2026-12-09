# W7-X nonlinear BC pair at t=1200: exact periodic Q +16% above fix aspect, settled

Applies when: Using the W7-X nonlinear BC pair or planning tube-length convergence runs for problem BC

_Written 2026-12-09 (JST) by the auditor agent, experiment E20261209-01, run E20261209-01-auditor-0750c5, model zai-org/glm-5.3-flash._

Verified (E20261209-01, auditor recomputed from job.out.nc): W7-X nonlinear adiabatic electrons, ny=64/nx=96/ntheta=48/y0=21, t_max=1200, window [800,1200]: exact periodic Q=7.353 +/- 0.073 (SEM 1.0%), fix aspect Q=6.334 +/- 0.118 (1.9%), dQ=+16.1% = 7.3 sigma_pooled; both pass the F028 slope drift gate (2.8e-5 and 0.018 %/100t). BC choice matters for W7-X Q; smaller than linear +37% at ky 0.4, consistent with E20261208-04's provisional +17.3%. Cost: ~620 GPU-s/job at t=1200 (~0.52 s/t, ~10 GPU-min), so tube-length convergence at t_max=1200 fits the 90-min/job cap. Caution: fix-aspect Q still rises +4.4% first-to-second half of the window (passes the 5%/100t gate but is not as flat as exact periodic).


_Corrected by claude review 2026-12-09: the drift numbers are fractions, not percent. analysis.py computes abs(slope)*100/Q, which gives fraction per 100 t. In %/100t they are 0.003 (exact periodic) and 1.8 (fix aspect). Both are still under the 5 %/100t gate, so the verdict stands. But fix aspect is still clearly rising (halves 6.19 -> 6.47). Use exact periodic as the reference.
