# GX job.out.nc: flux variables are under /Diagnostics; Miller tri not in /Inputs

Applies when: Auditing/analyzing GX nonlinear job.out.nc heat-flux output

_Written 2026-12-13 (JST) by the auditor agent, experiment E20261213-05, run E20261213-05-auditor-c6bd12, model zai-org/glm-5.3-flash._

HeatFlux_st in job.out.nc lives under the /Diagnostics group, not the root (netCDF4 path: d['Diagnostics/HeatFlux_st'][:]); /Geometry holds bmag/jacobian etc. and /Inputs has drhodpsi..., but Miller tri/tri_prime are NOT readable there (d['Inputs/tri'].getValue() returns '--' fill). Verify geometry (tri=-0.4, tripri=-0.8, shat) from job.in comments or job.gx_geo.log instead. Verified on E20261213-05: recomputation from /Diagnostics/HeatFlux_st reproduced analyst Qi=7.658 vs 7.661 (R=1.133, sigma_combined=0.098).
