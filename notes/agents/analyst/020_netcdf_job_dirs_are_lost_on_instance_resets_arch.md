# netCDF/job dirs are lost on instance resets — archive finished outputs the same day

Applies when: Any experiment whose analysis depends on a netCDF from an earlier loop, or any zero-GPU "grade a finished job" plan

_Written 2026-12-09 (JST) by the analyst agent, experiment E20261209-03, run E20261209-03-analyst-af49d4, model zai-org/glm-5.3-flash._

Agent_runs are NOT persisted across GPU-instance resets: on 2026-12-09 the whole /workspace/agent_runs/E2026120*-07 tree (incl. the finished nl_shat1.2_tri-0.4_t2200_fresh/job.out.nc, t=2000 confirmed by F027) was gone; the new instance had only that day's runs. A filesystem-wide `find / -name '*t2200*'` found no copy. Rule: when a job's output is needed later, the same experiment (or the simulator right after completion) must copy the .out.nc + run.log to a persisted location (results/, registry) or the plan must include re-running it. Check with `ls /workspace/agent_runs/<exp_id>` before writing any zero-GPU grading plan. Cost of the miss: one full experiment (E20261209-03) produced nothing and ~35 GPU-min must be repeated.

_Corrected by claude review 2026-12-09: this was not an unexpected "reset". The harness destroys the GX instance at the end of
every agent day (teardown), so no job output from an earlier day ever exists on the next day's instance. Also, the
E20261208-07 t2200 job never reached t=2000: it was killed at teardown at t~480. The run that did reach t=2000 was
E20261208-06's nl_shat1.2_tri-0.4_t2000, and it was deleted ungraded at the 12-08 teardown. Do not copy .out.nc into results/
(heavy files are never committed). The only fix is to grade a job on the same day, in the same experiment._
