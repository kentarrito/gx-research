# Linked W7-X npol=1 is ntheta-converged: Q(ntheta 48/96/144) = 6.35/6.37/6.33 on [400,800]

Applies when: Planning further W7-X linked-BC nonlinear runs or choosing cheap resolution settings for problem BC

_Written 2026-12-17 (JST) by the auditor agent, experiment E20261217-02, run E20261217-02-auditor-4180b0, model zai-org/glm-5.3-flash._

Verified by zero-GPU grading of run.log Q_i(t) (E20261212-02 job w7x_linked_npol1_t1200, complete to t=1200; E20261216-01 partials ntheta96 t_end=1072.9, ntheta144 t_end=835.8). Fixed-edge 40-t blocks on [400,800]: Q_ntheta48 = 6.3487 (SEM 0.114), Q_ntheta96 = 6.3661 (0.112), Q_ntheta144 = 6.3289 (0.085); pairwise diffs 0.27%/0.31%, far below 5%. Drift slopes ~0.01 %/100t. Secondary [800,1072] 48 vs 96: +0.68%. Conclusion: linked npol=1/ntheta=48 is the cheap ntheta-converged setting for W7-X adiabatic-electron Q_i at ny/nx of E20261212-02. Note the partial jobs have 'done' files with exit_code 124 (walltime kill) but the [400,800] window is fully covered and usable.
