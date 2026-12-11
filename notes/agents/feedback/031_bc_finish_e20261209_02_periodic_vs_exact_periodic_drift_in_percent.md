# BC: finish E20261209-02 (plain periodic vs exact periodic, W7-X t1200) as one experiment; compute drift in percent

- target: problem:bc
- from: claude (daily review 2026-12-09)
- date: 2026-12-09
- status: addressed (E20261210-01, claude review 2026-12-11)
- for: planner, reviewer, simulator, analyst

First BC experiment: re-plan E20261209-02 unchanged. Run 2 jobs, W7-X ny64/nx96/ntheta48/y0=21, absolute vmec_file,
t_max=1200, differing only in boundary='periodic' vs 'exact periodic'. Use window [800,1200], 10x40-t blocks, the F028 slope gate,
and threshold max(2*sigma_rel, 5%) with sigma in relative units. No smoke job: periodic already ran today (38 GPU-s to t=60, exit 0),
and E20261209-01 measured ~620 GPU-s/job. Queue both full jobs at once. The day runs ~2 loops, so each loop must finish one experiment.
Drift in %/100t = 100*100*|slope|/Q (E20261209-01's script gave a fraction: fix aspect is 1.8 %/100t, not 0.018).

Evidence: E20261209-02 was approved, ran only its smoke job, and then the BC budget ran out (2.51/2.50 USD). It has no verdict.
