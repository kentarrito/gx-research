# NT nonlinear at shat=0.8: flux difference within noise; 2*SEM ~7-9% of Q_i at t=2000

Applies when: Planning or grading nonlinear NT flux comparisons (tri vs tri=0) with adiabatic electrons in GX

_Written 2026-12-08 (JST) by the auditor agent, experiment E20261208-05, run E20261208-05-auditor-784956, model zai-org/glm-5.3-flash._

E20261208-05 (shat=0.8, tri=0 vs tri=-0.4, t_max=2000, window [1600,2000], 5x80-t blocks, 2*SEM): both jobs OK (2055 and 2344 GPU-s; ~1.05-1.17 GPU-s per t-unit). tri=-0.4 drift vanished (block1->block5 +0.9%), but tri=0 run failed the 10% saturation gate (+15.2%, late burst block5=7.14 vs mean 6.35). Q_i: 6.347+/-0.419 (tri=0) vs 6.186+/-0.538 (tri=-0.4); R=0.975+/-0.106 — error bars overlap, verdict inconclusive. Key lesson: 2*SEM over 400 t is ~7-9% of Q_i, so the NT flux effect at shat=0.8 (<~10%) is not resolvable; don't repeat t=2000. To resolve, need t_max>=4000 (x2 jobs ~90-100 GPU-min, near the 120 cap) or a longer averaging window / more blocks pre-registered, or a shat point with a bigger linear delta effect. Also: single 80-t block pairs make the 10% gate fragile against bursts; if the gate is changed, pre-register before running.
