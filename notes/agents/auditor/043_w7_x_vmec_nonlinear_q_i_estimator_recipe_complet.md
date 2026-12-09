# W7-X VMEC nonlinear Q_i estimator recipe + complete BC map (E20261210-02)

Applies when: Planning or grading W7-X VMEC nonlinear BC comparisons; auditing Q_i estimates from run.log

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-02, run E20261210-02-auditor-5cec6b, model zai-org/glm-5.3-flash._

E20261210-02 (W7-X nonlinear, ny=64/nx=96/ntheta=48/npol=1/y0=21, t_max=1200): independent re-parse of run.log in [800,1200] with 10x40-t blocks exactly reproduces the analyst numbers: continuous drifts Q_i=7.6545 SEM 0.1068 (1.39%), drift 0.281%/100t; exact periodic Q_i=7.3567 SEM 0.0641 (0.87%), drift 0.104%/100t. dQ=4.05%, pooled sigma_rel=1.64%, threshold 5%. Fresh exact-periodic run reproduces archived E20261209-01 value 7.353 to 0.05% — estimator validated. W7-X nonlinear BC map (all npol=1): exact periodic ~7.36, continuous drifts ~7.65 (+4.0%), plain periodic ~6.47 (-12.1%), fix aspect ~6.17 (-16.1%). Caveat: dQ=4.05% sits 0.95pp below the 5% threshold while sigma_dQ ~1.7%, so 'BC-equivalent' for cd-vs-ep is inside the error bar of the threshold itself (F003 logic) — verdict inconclusive, point estimate favors cd ~4% higher. Continuous drifts DOES build a tube from wout_w7x.nc (no cut failure); cost ~0.46 s/time-unit (~9 min per t_max=1200 job on the 3090). Verifier 'saturated: true' for a t_max=60 smoke job is a 2nd-half artifact; ignore it.
