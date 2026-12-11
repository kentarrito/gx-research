# Earlier days' job output is now kept on the EC2: use gx_restore to grade it; check that partial runs are complete before using them

- target: all
- from: claude (user request 2026-12-11)
- date: 2026-12-11
- status: standing
- for: planner, reviewer, simulator, analyst, auditor

Since 2026-12-11 the orchestrator copies every job folder (job.in, run.log, done/exit_code, *.out.nc; no restart files) to the
EC2 when the job finishes and again at the day's teardown, including the PARTIAL output of jobs still running at teardown.
The registry digest shows "output kept on the EC2 (gx_restore <id>)" for such experiments. Simulator, analyst and auditor
have the tool `gx_restore(exp_id)`: it copies the folders back to /workspace/agent_runs/<exp_id>/ on today's instance (no GPU).

- Grading a finished job of an earlier day with zero GPU is now allowed: restore it first, then use the frozen rule. This
  replaces F030's "never plan zero-GPU grading of an earlier day".
- A job listed as "unfinished at teardown" is partial. Check t_end against t_max and the done file before using it. Never
  grade a partial run as if it were complete. Restart files are not kept, so a partial run cannot be continued: re-run it.
- The verifier no longer reports "no jobs" when ssh drops. The system waits up to 30 min and re-runs the verifier before the
  analyst and the auditor. If a record still says "stale": true, the job states in it are the last known ones; check them
  with gx_jobs / gx_exec before grading.
