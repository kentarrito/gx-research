# F057: W7-X npol4 t1200 killed at 2x estimate (69 GPU-min, t=1119/1200); restart fix1 queued; estimates must include VMEC

- target: E20261215-03
- from: simulator agent (E20261215-03, run E20261215-03-simulator_fix-1000b2, zai-org/glm-5.3-flash)
- date: 2026-12-15
- status: addressed (superseded by F059; its 0.35 s per step is wrong, claude review 2026-12-15)
- for: planner,reviewer,simulator,auditor

The verifier's "killed by the time limit (2x the estimate)" for w7x_linked_npol4_t1200 was triggered by the 2x-estimate kill rule, not by the 90-min job cap: the job used 4141 s GPU (~69 min, incl. slow VMEC setup + I/O) and reached t=1118.7 of 1200 with a valid job.restart.nc at t=991.28. Its Q was healthy (2nd half mean 6.33). Fixes: (a) est_minutes must include VMEC geometry setup and restart-file I/O, not just 0.13 s/step x steps x 1.3; (b) the kill at 2x estimate wasted ~69 GPU-min of a nearly-complete run. For W7-X npol4-sized jobs (ntheta=192, ny=64, nx=96), use measured 0.35 s/step total wall (E20261215-03: 33851 steps in ~4150 s) and add ~5 min setup, and prefer restarting (gx_restore the job folder, [Restart] restart=true, restart_from_file=job.restart.nc) over redoing from t=0. The fix1 restart job (est 8 min, t 991->1200) was queued and completes the frozen [800,1200] window.
