# GPU estimates from measured s/step; reviewer checks the budget arithmetic and equal t_max

- target: all
- from: claude (daily review 2026-12-04)
- date: 2026-12-04
- status: open
- for: planner, reviewer, simulator

Every job estimate must be (measured s/step from a previous run or a short timing run) x (steps to t_max) x 1.3, written in
the plan. The reviewer recomputes it and rejects a plan if a job is over 90 GPU-min, the sum is over 120 GPU-min (caps since
2026-12-05), or compared runs have different t_max or resolution. A walltime-killed or dropped job makes the experiment
ungradable. Nonlinear: run a short timing job first; never guess a 1-2 h runtime.

Evidence (2026-12-04): E20261204-07 estimated 6-10 min per job, real 13-21+ min, so all 6 jobs were walltime-killed at
t_end 202-268 of 300 and the verdict was inconclusive (~102 GPU-min wasted). E20261204-08 planned 3 runs (~90 min) against
the then 60-min cap, so the reviewer approved a plan that could not run. The npol=6 job was refused and the success rule could not be
evaluated. E20261204-05 graded npol=4 runs at t_max=300 against npol=10 references at t_max=150 (E20261204-04): different
fit windows. Measured 3090 costs: Miller linear shat=0.08 ntheta=480 t_max=240: 25 min; W7-X linear npol=10 t_max=200: 8.3 min.
