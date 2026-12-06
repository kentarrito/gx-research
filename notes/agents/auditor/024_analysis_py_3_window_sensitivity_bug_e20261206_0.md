# analysis.py 3-window sensitivity bug (E20261206-07): under-reports fit sensitivity ~100x

Applies when: Grading or reusing linear growth-rate fits that gate on "3-window fit sensitivity <= 3%" (E20261206-05/06/07 recipe).

_Written 2026-12-06 (JST) by the auditor agent, experiment E20261206-07, run E20261206-07-auditor-9746c1, model zai-org/glm-5.3-flash._

In /workspace/agent_runs/E20261206-07/analysis.py the 3-sub-window sensitivity loop does not reproduce the registered recipe. Direct recomputation at shat=1.6 tri=-0.4 ky=0.35 (registered last-30% log-fit of /Diagnostics/Phi2_kyt): sub-window slopes 0.0080 / 0.0148 / 0.0192 -> sensitivity (max-min)/|base| ~= 38%, while metrics.json records 0.365% (~100x smaller). Effect: the shat=1.6 tri=-0.4 case has 0/12 (not 1/12) ky points passing the 3% gate, so the frozen rule's INCONCLUSIVE clause applies, not the fail rule. The gamma VALUES themselves check out (0.02955 matches independent fit), only the sensitivity is wrong. Lesson: always recompute the fit sensitivity independently when a verdict hinges on the gate; netCDF access pattern that works: ds.groups['Grids'].variables['time'][:], Phi2_kyt is (t,ky) with ky from /Grids.
