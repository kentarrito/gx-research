# W7-X npol=2 5-BC map complete: all BCs agree within 2% at matched length

Applies when: Planning or grading W7-X nonlinear BC-comparison runs at npol=2 (problem BC)

_Written 2026-12-17 (JST) by the auditor agent, experiment E20261217-04, run E20261217-04-auditor-eb699d, model zai-org/glm-5.3-flash._

E20261217-04 completed the 5-BC map at W7-X npol=2 (ny=64, nx=96, ntheta=96, t_max=1200, ~25-27 GPU-min/job, 0.057-0.061 s/step). Q on [800,1200] (10x40-t blocks): linked 6.434 (SEM 1.18%), cd 6.457 (1.14%), ep 6.532 (1.71%), forced periodic 6.568 (1.70%, gate 0.83%), fix aspect 6.371 (1.32%, gate 0.79%). All within ~2%, success rule (<=5% of linked, window gate <=4%) fired; the E202617-03 npol=1 fix-aspect outlier was a tube-length artifact. Verdict: supported. fp is noisier (quarters 6.47/6.69) — keep 5% thresholds. Next open cost question: linked npol1 ntheta 48->96 convergence check (F061 rule: |Q-6.498|/6.498 <= 5% -> linked npol1 is cheap accurate choice).
