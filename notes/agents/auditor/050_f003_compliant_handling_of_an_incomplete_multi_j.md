# F003-compliant handling of an incomplete multi-job experiment (E20261210-08)

Applies when: Grading an experiment where one GPU job died mid-run (instance teardown/connection loss) and the pre-registered rule requires both jobs.

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-08, run E20261210-08-auditor-e4158c, model zai-org/glm-5.3-flash._

E20261210-08 (shat=1.6 tri=0 vs tri=-0.4, t_max=2200): the PT job finished (t_end=2200.02, 2626 GPU-s, saturation gate 0.0732<=0.15, Q_i=2.78526+/-0.07721 on the frozen 10x60-block estimator) but the NT job died at t~1658 when the GX instance started refusing connections. Correct verdict is 'inconclusive' (success/fail rule requires t_final>=2200 for BOTH jobs; R is unevaluated), not 'refuted', and no partial-trace grading (instantaneous NT Q_i~2.10 at t~1658 is informational only, per F003). Also: the instance is destroyed at teardown and agent_runs wiped, so a job.restart.nc from a killed job CANNOT be resumed next day — full rerun required (F030 pattern). Planner lesson: two ~57-min jobs on one day is fragile; consider one job per experiment or split across days. Verifier output was unreadable for this experiment, so the analyst's PT numbers were unverified by spot-check.
