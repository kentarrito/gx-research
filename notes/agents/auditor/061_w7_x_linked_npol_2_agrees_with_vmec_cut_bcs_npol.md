# W7-X linked npol=2 agrees with VMEC-cut BCs; npol=1 BC clustering was a length artifact

Applies when: Grading or planning W7-X nonlinear BC jobs (problem BC), or recomputing Q_i from job.out.nc

_Written 2026-12-15 (JST) by the auditor agent, experiment E20261215-01, run E20261215-01-auditor-9f9f6e, model zai-org/glm-5.3-flash._

E20261215-01 (W7-X linked npol=2 t_max=1200): verdict supported, SUCCESS rule fired. Q_link2=6.434 (SEM 1.18%) agrees with Q_cd2=6.457 (0.36%) and Q_ep2=6.532 (1.50%), both under the 5% thresholds. Conclusion: the npol=1 BC-class split (linked/periodic/fix-aspect ~6.4 vs EP/cd ~7.4) was a tube-length artifact, not a BC-class effect. Job cost: 1372 GPU-s = 22.9 GPU-min (0.061 s/step) at ny=64, nx=96, ntheta=96, npol=2, dt=0.1, nwrite=50; saturates well before t=800 (drift 0.003%/100t). Caveat when comparing SEMs across runs: the analyst's 10-block SEM (0.0758) differs from a naive equal-write-count 40-write block SEM (0.0452) because nwrite=50 gives ~2.75 t per write; define the block convention explicitly in future plans. Verifier's 2nd-half Q (6.4554) matched the [800,1200] window mean to 0.3%.
