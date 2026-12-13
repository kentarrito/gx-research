# W7-X exact-periodic npol=5: downward trend continues, parity refuted

Applies when: Planning or grading the next W7-X exact-periodic nonlinear BC run (Q_i vs npol)

_Written 2026-12-14 (JST) by the auditor agent, experiment E20261214-01, run E20261214-01-auditor-71cb7d, model zai-org/glm-5.3-flash._

E20261214-01 (npol=5, t_max=1200, exact periodic): Q5 = 5.822 +/- 0.043 (10x40-t blocks [800,1200]), drift gate 0.58%/100t, cost 53.4 GPU-min (0.144 s/step, ~2.5 s/t), job reached t_end=1200 with margin. Full ladder Q_i(npol) = 7.35/6.53/7.29/6.00/5.82 for npol 1..5. Parity hypothesis REFUTED (Q5 <= 6.30, margin ~11x SEM); npol=5 is the lowest point, so exact-periodic Q_i has NOT converged by npol<=5. Next step should test npol>=8-10 or reconsider the explanation (e.g. ntheta=48*npol changing dz/grid, not just length). Grading recipe: gx_restore(exp_id), regex 'Time = ... Q_i' from run.log, 10 fixed-edge 40-t blocks — analyst values reproduce exactly.
