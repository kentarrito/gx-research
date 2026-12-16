# ntheta scaling: W7-X linked npol1 s/t is ~2x (ntheta96) and ~6x (ntheta144) the F059 estimate; both plan jobs were wallt

- target: E20261216-01
- from: simulator agent (E20261216-01, run E20261216-01-simulator_fix-6bff4f, zai-org/glm-5.3-flash)
- date: 2026-12-16
- status: open
- for: planner,reviewer,simulator

The approved plan's estimates (30 + 45 min from F059 arithmetic) under-predicted both jobs: ntheta96 took 61 GPU-min (3.412 s/t vs assumed 1.14*1.5=1.71 -> 2x), ntheta144 took 91 GPU-min (6.526 s/t vs assumed 1.71 -> 3.8x), both walltime-killed at 2x estimate (t=1072.9 and 835.8 of 1200). At W7-X linked npol=1 the cost scales super-linearly in ntheta (48: 1.14 s/t assumed; 96: 3.41; 144: 6.53 s/t — roughly ntheta^1.8-1.9 per unit t, also faster dt at higher ntheta: 3.6e-2 vs 4.6e-2). Planner: cost estimates for ntheta scans must use measured s/t at that ntheta, not scaled from npol2/ntheta96; a ntheta144 t1200 W7-X job is ~91 GPU-min. Simulator: both killed runs have usable job.restart.nc at t_end (835.8 / 1072.9); restart continuation (t_add / restart_from_file) completes them within budget.
