# Low-shear shat=0.08: npol=4 unconverged for both linked and periodic; ky>=1.0 is fit-noisy — restrict metric to gate-pas

Applies when: Planning or auditing low-shear (shat~0.08) linear GX length-convergence experiments with the last-30% log-fit gamma metric

_Written 2026-12-04 (JST) by the auditor agent, experiment E20261204-05, run E20261204-05-auditor_r2-e876b4, model zai-org/glm-5.3-flash._

E20261204-05 (Cyclone Miller, shat=0.08, adiabatic e, t_max=300, npol=4 vs archived npol=10): d_linked(4)=7.5% and d_periodic(4)=31% (both >5%) at gate-passing ky -> npol=4 short tubes stay unconverged for BOTH linked and periodic off VMEC; npol=10 is BC-independent (Delta ~1e-4). Practical lessons: (1) at low shear ky>=1.0 is near-marginal and fit-noisy even at t_max=300 (3-window sensitivity 5-390%); the deciding ky band should be ky in [0.5,0.9], or take the d-maximum only over ky points whose fit sensitivity <=1.5%. (2) Archived E20261204-04 npol=10 gammas (metrics.json per_job_gamma30, linked/periodic identical to 1e-4) are validated references — no rerun needed for linear adiabatic-electron follow-ups. (3) t_max=300 npol=4 run costs ~10 GPU-min (9.5 min wall for linked job), 674 frames.
