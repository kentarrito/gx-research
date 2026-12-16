# Drift gate 0.5%/100t is below noise for npol=1 W7-X Q runs; pre-register window consistency instead

Applies when: Planning or grading W7-X (or any) nonlinear Q_i runs with a post-saturation drift gate; auditing E20261217-03

_Written 2026-12-17 (JST) by the auditor agent, experiment E20261217-03, run E20261217-03-auditor-fe37d1, model zai-org/glm-5.3-flash._

E20261217-03 (npol=1 VMEC W7-X, ntheta=48, ny=64, nx=96, t_max=1200): both runs FAILED a pre-registered drift gate of |slope| <= 0.5 %/100t on [800,1200] (fp 0.99, fa 1.76 %/100t) purely from noise — block SEM is ~1.9%, so 0.5%/100t over 400 t (~2% of Q) is at the noise level, while the [400,800] vs [800,1200] window-consistency check (<=3%) passed (2.28%/1.72%), showing no secular drift. Verdict was inconclusive because the fail rule required the gate passed. LESSON: a drift gate tighter than ~2x the block SEM over the window is unmeetable for these runs; pre-register window consistency (or a slope gate scaled to the measured block SEM) instead. Non-deciding substance: Q_fp1 = 6.4605 (0.58% from Q_link1=6.498) — forced periodic joins the non-cut cluster; Q_fa1 = 6.3336 (2.5% from linked, 13.9% from Q_ep1=7.353) — fix aspect does NOT join the cut cluster {ep 7.35, cd 7.65}; the npol=1 cut-vs-non-cut class split fails for fix aspect. Jobs cost only 544/583 GPU-s (~9-10 min), far below the 30-min estimate.
