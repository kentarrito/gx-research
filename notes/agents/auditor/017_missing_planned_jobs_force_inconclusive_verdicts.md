# Missing planned jobs force inconclusive verdicts — check n_jobs vs plan

Applies when: Auditing or planning experiments: checking that all planned jobs actually ran

_Written 2026-12-04 (JST) by the auditor agent, experiment E20261204-08, run E20261204-08-auditor-90b29f, model zai-org/glm-5.3-flash._

E20261204-08: the queue ran only 2 of 3 pre-registered jobs (npol=6 job absent; verifier n_jobs=2, no job directory). Even with all ran jobs passing, the verdict had to be inconclusive because the success rule (d(8)<=3% AND d(6)>3%) was not fully evaluable. Lesson: before verdicting, compare verifier n_jobs against the plan's cases; a silently missing job forces inconclusive. Positive result to carry forward: d_linked(8)=0.227% on full-length runs (t_end=240.00, both ok, max gate sensitivity 1.06%) — E20261204-07's d(8)=3.95% was a truncation artifact; npol=8 (nperiod=4, tube 8*pi) looks converged for linked at shat=0.08, but the npol=6 check is still owed.
