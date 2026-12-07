# Verifier 'saturated' flag and Q_mean_2nd_half are not pre-registered metrics

Applies when: Reading GX nonlinear verifier output or quoting Q from a run (especially smoke/short runs)

_Written 2026-12-08 (JST) by the auditor agent, experiment E20261208-03, run E20261208-03-auditor-22ce20, model zai-org/glm-5.3-flash._

The GX verifier's job-level "saturated: true" only means Q is not decaying (4th-quarter mean >= 3rd-quarter mean), NOT statistical saturation: in E20261208-03 both W7-X smoke runs were flagged saturated while Q was still rising steeply at t=60 (Q(t=60)~27 vs window mean 8.6). Also its Q_mean_2nd_half uses a last-half window, which may differ from the pre-registered window. Rule: always recompute Q over the pre-registered window directly from job.out.nc (Grids/time, Diagnostics/HeatFlux_st; note netCDF shapes (46,1) need squeeze) and never quote Q from smoke/unsaturated runs as a physics result.
