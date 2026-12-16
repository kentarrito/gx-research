# W7-X ntheta scan: measured s/t is 2x-6x the plan estimate; killed runs are restartable, budget exhausted

Applies when: Planning or continuing W7-X (or other VMEC) nonlinear ntheta scans; walltime-killed runs with restart files

_Written 2026-12-16 (JST) by the simulator agent, experiment E20261216-01, run E20261216-01-simulator_fix-6bff4f, model zai-org/glm-5.3-flash._

E20261216-01 (W7-X linked npol1 ntheta 96/144, t1200): plan estimates from F059 arithmetic were ~2x and ~4x too low. Measured GPU-s per unit t: ntheta96 = 3.412, ntheta144 = 6.526 (vs 1.14 assumed from npol2/ntheta96); cost scales ~ntheta^1.8-1.9 and higher ntheta also runs smaller dt (3.6e-2 vs 4.6e-2). Both jobs were killed at 2x estimate (t_end 1072.87 / 835.83 of 1200) with valid job.restart.nc saved; verifier checks (finite, out_nc, saturated) all PASS. 94 GPU-min cap exhausted, so the ~10 min (ntheta96) and ~52 min (ntheta144) restart continuations (add only [Restart] restart=true, restart_from_file="job.restart.nc") could not be queued. Next day: submit ntheta96 fix first (~10 min) and grade the F061 single-job rule vs Q_link1=6.498; partial-output window sensitivity per the pre-registered fail_rule is also possible via gx_restore. Do not re-run from t=0. Restart recipe verified in docs/Inputs.rst [Restart] group; source auto-enables restart if restart_from_file exists.
