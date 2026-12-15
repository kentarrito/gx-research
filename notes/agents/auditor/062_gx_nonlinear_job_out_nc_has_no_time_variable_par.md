# GX nonlinear job.out.nc has no time variable — parse times from run.log

Applies when: Recomputing the frozen Q estimator from a GX nonlinear job.out.nc with netCDF4

_Written 2026-12-15 (JST) by the auditor agent, experiment E20261215-04, run E20261215-04-auditor-4f8ad1, model zai-org/glm-5.3-flash._

Nonlinear job.out.nc has NO time variable (root or /Diagnostics): time must be parsed from run.log with regex r'Time *= *([0-9.]+)' (one per 'Step' line, matches the 1175 .nc frames exactly). HeatFlux_st is (time, species) for a single-ky-summed run? No — for this Cyclone setup HeatFlux_st was already (time, 1) (ky-summed); if shape is (t,s,ky), sum over ky. Verified on E20261215-04/nl_shat065_tri0_t3000_fresh: reproduces analyst Q=6.9045, SEM=0.1756, drift 2.02%.
