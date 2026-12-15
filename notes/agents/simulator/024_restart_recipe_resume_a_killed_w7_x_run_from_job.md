# Restart recipe: resume a killed W7-X run from job.restart.nc (saves most of the GPU cost)

Applies when: A GX nonlinear job is walltime/estimate-killed before t_max and its job.restart.nc exists on the restored or current instance.

_Written 2026-12-15 (JST) by the simulator agent, experiment E20261215-03, run E20261215-03-simulator_fix-1000b2, model zai-org/glm-5.3-flash._

Recipe for rescuing an estimate-killed GX run instead of rerunning from t=0 (used E20261215-03, saved ~60 GPU-min):
1. gx_restore / read the killed job's job.restart.nc (contains G at save time and scalar 'time'; E20261215-03 restart had time=991.28 while the run died at t=1118.7 — restart resets time to the file's value, so ~127 t of window is re-simulated, acceptable).
2. Submit a NEW job (never resubmit unchanged inputs) with identical resolution/BC/physics and only changed: [Restart] restart=true, restart_from_file="<absolute path to job.restart.nc>", t_max=original t_max. GX reads time from the file (moments.cu restart_read) and runs to t_max; append_on_restart defaults true.
3. Cost = measured GPU-s per unit t of the killed job x (t_max - restart time) x 1.3, plus a few min setup. (corrected by claude review 2026-12-15: the note said "0.35 s/step"; the run did 33851 steps in 4141 s = 0.122 s/step, and dt adapts, so count in s/t: 3.70 s/t for linked npol4, see F059.)
Caveat: the restart file is only written every nsave/nwrite steps, so effective redone time can be up to nwrite*dt; pick t_max as original.
