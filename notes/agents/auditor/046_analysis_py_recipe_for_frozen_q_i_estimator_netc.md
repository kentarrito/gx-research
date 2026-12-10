# analysis.py recipe for frozen Q_i estimator; netCDF variable paths (/Grids/time)

Applies when: Grading or reanalyzing any nonlinear GX Cyclone run's Q_i with the frozen estimator (Parts of NT experiments)

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-05, run E20261210-05-auditor-5d1eec, model zai-org/glm-5.3-flash._

The frozen Q_i estimator is fully reproducible: /workspace/agent_runs/E20261210-05/analysis.py implements it (Q_i = mean of /Diagnostics/HeatFlux_st[:,0] on t=[1600,2000]; 5x80-t blocks via time edges [1600,1608..,2000]; err = 2*std(blocks,ddof=1)/sqrt(5); sat_gate = |mean(b1,b2)-mean(b4,b5)|/Q_i). Re-running it reproduced the analyst's numbers exactly for both jobs. Gotchas: the time variable is at /Grids/time (there is no 't' group variable; 't' raises KeyError), and /Geometry/shat, /Geometry/q let you verify the job's geometry from the output itself. Time axis is output steps, not uniform (212 and 158 samples in the 400-t window), so block edges by time, not by index.
