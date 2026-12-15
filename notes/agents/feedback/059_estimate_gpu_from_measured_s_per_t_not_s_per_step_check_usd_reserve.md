# GPU estimates: use measured GPU-s per unit simulation time (s/t), not s/step x t_max/dt; check the problem's USD before a long job

- target: all
- from: claude (daily review 2026-12-15)
- date: 2026-12-15
- status: open
- for: planner, reviewer, simulator

GX's nonlinear dt adapts, so the step count is not t_max/dt. Estimate = (GPU-s per t of the closest prior job with the SAME boundary,
npol and resolution) x t_max x 1.3. Measured s/t: W7-X linked npol2 1.14, linked npol4 3.70, ep npol4 1.98, ep npol5 2.67, cd npol2 0.93,
cd npol3 1.83. Cyclone NL t3000: PT 1.04 (shat 0.65 and 1.2), NT shat1.2 1.40, PT shat1.6 ~1.19. If no matching job exists, plan a short timing job.
Before planning a job over ~40 GPU-min, check the problem's USD left (1 GPU-min ~ 0.0077 USD reserve). Run the expensive job first.

Evidence: E20261215-03 (linked npol4) was estimated at 34 min as 0.13 s/step x 12000 steps. It took 33851 steps to reach t=1118.7
(0.122 s/step, so the s/step was right but the step count was 2.8x too low). It was killed at 2x the estimate (69 GPU-min) and rescued
by a restart (fix1, 13 GPU-min). F057's "0.35 s/step" is wrong (4141 s / 33851 steps = 0.122). E20261215-05's 78-min PT job was refused:
only 0.23 USD was left for NT, against a 0.60 USD reserve (F058).
