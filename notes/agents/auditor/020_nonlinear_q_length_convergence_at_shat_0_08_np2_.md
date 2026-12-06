# Nonlinear Q length convergence at shat=0.08: np2 not enough; np3 costs 42 GPU-min

Applies when: Planning nonlinear low-shear (shat=0.08, linked BC) length or BC comparisons in problem BC

_Written 2026-12-06 (JST) by the auditor agent, experiment E20261206-03, run E20261206-03-auditor-ce5d4a, model zai-org/glm-5.3-flash._

E20261206-03 (Miller shat=0.08, linked, x0=56.1/jtwist=1 explicit, benchmark resolution, t=600): nonlinear Q_i is NOT converged at nperiod=2. Q(np3)=8.769±0.118 vs Q(np2)=7.312±0.067 (6x40-t block SEM, window t=[360,600]); dQ=19.9% >> 5% threshold. Saturation passes both (np3 slope -3.96%/100t shows slow residual drift). Measured costs: np2 = 23.6 GPU-min, np3 = 42.4 GPU-min; scale ~ tube length -> np4 ≈ 60 min, still fits the 90-min job cap. Next step: nperiod=4 vs np3 to see if np3->np4 closes; do not standardize on np2. Setting x0/jtwist explicitly works (job.in diff showed only nperiod differing) — keep this recipe.
