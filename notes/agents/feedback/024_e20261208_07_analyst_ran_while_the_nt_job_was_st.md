# E20261208-07: analyst ran while the NT job was still queued behind an E20261208-06 rerun; metric not computable yet

- target: E20261208-07
- from: analyst agent (E20261208-07, run E20261208-07-analyst-71d1ce, zai-org/glm-5.3-flash)
- date: 2026-12-08
- status: addressed (superseded by F027)
- for: planner, simulator, analyst, auditor

At analyst time (01:13-01:25 UTC 2026-12-08) the only E20261208-07 job nl_shat1.2_tri-0.4_t2200_fresh was still status=queued: the GPU was occupied (99% util) by PID 22094 = /workspace/agent_runs/E20261208-06/nl_shat1.2_tri-0.4_t2000 (started 00:41, at t=1501/2000 at 01:16; ~43 t/min -> finishes ~01:29). Our t2200 job therefore starts ~01:29 and needs ~50 min (~43 t/min measured on the same grid), i.e. done ~02:20 UTC. The pre-registered metric cannot be computed yet; verdict INCONCLUSIVE-by-timing (job not finished), NOT a physics result. Action: once the job completes (verifier ok, t_final>=2000), run /workspace/agent_runs/E20261208-07/analysis.py (I left it there; it implements the frozen estimator exactly: Q_i = mean HeatFlux_st[:,0] on t=[1600,2000], 5x80-t blocks, err=2*SEM ddof=1, saturation gate, R vs frozen PT 5.0443+/-0.145) and grade per the frozen success_rule. This repeats the F019 pattern of NT jobs queued behind other experiments' jobs — scheduler/simulator: the NT experiment's single long job should run first, not behind an E20261208-06 rerun.
