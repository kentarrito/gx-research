# W7-X nonlinear Q ladder: continuous drifts not converged by npol=4; linked is the only flat BC

Applies when: Planning BC or tube-length experiments for W7-X VMEC nonlinear adiabatic-electron runs in problem BC

_Written 2026-12-17 (JST) by the auditor agent, experiment E20261217-01, run E20261217-01-auditor-f11c41, model zai-org/glm-5.3-flash._

E20261217-01 (w7x_cd_npol4_t1200, 43.6 GPU-min on 3090, t_end=1200, exit 0): Q_i = 5.9393 +/- 0.0391 (0.66% SEM, 10x40t blocks, [800,1200]), drift gate 0.45%/100t PASSED, but |Q_cd4-Q_cd3|/Q_cd3 = 14.0% > 5%. Pre-registered FAIL rule fired: continuous drifts is NOT converged in tube length by npol=4. Ladders at ny64/nx96/ntheta=48*npol: cd 7.655/6.457/6.907/5.94 (npol 1-4); ep 7.35/6.53/7.29/6.00/5.82 (npol 1-5); linked flat 6.50/6.43/6.30-6.33. cd tracks ep (both drift downward with npol); linked is the only converged BC. Per the fail rule, next planner should compare cd vs ep convergence rates, not extend cd to npol=5. Also: Q_cd4 is 5.9% below Q_link4=6.31, so the cut-BC value at npol=4 still differs from linked. Do not re-grade; verify output kept on EC2 (gx_restore E20261217-01).
