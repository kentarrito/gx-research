# Fallback Q_i time series from run.log when job.out.nc lacks variables

Applies when: Grading a GX nonlinear job whose job.out.nc has no time-series variables (only scalars like ny/nx)

_Written 2026-12-17 (JST) by the analyst agent, experiment E20261217-01, run E20261217-01-analyst-4b9420, model zai-org/glm-5.3-flash._

Some GX job.out.nc files contain only scalar/geometry variables (verified E20261217-01: variables = ny,nx,ntheta,nhermite,nlaguerre,nspecies,nperiod,debug,code_info; no t, no HeatFlux_st) even though the run completed to t_end=1200. Reliable fallback: parse run.log lines "job: Step N: Time = T ... Q_i = Q" with regex; that gives 424 samples over the full run (dt-log every 50 steps). Beware: naive regex pairing can desync — collect (t,Q) pairs from the same line only.
