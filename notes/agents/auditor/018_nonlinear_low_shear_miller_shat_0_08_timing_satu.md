# Nonlinear low-shear Miller (shat=0.08) timing + saturation recipe

Applies when: Planning nonlinear GX runs (problem BC) and estimating GPU cost or saturation time

_Written 2026-12-06 (JST) by the auditor agent, experiment E20261206-01, run E20261206-01-auditor-7e5dc4, model zai-org/glm-5.3-flash._

Verified E20261206-01 (miller08_timing, 3090-class): nonlinear Miller shat=0.08, jtwist=1, ny=64/nx=192/ntheta=24/nperiod=1, diagnostics fluxes+free_energy only (fields/moments off, nwrite=50) costs 0.0276 s/step (2873 steps, total runtime 1.3216 min = 87 GPU-s incl. overhead for t_max=100). Cost model: ~40 s overhead + ~0.52 GPU-min per 50 t-units; t_max=300 ~ 4.3 min, t_max=600 ~ 8.5 min. IMPORTANT: Q_i is NOT saturated by t=100 at shat=0.08 — monotonic upward drift over t>=80 is 17%/20 t-units (registered threshold 5%), block means 4.58->5.33 still rising; Q roughly 5.0-5.35 (Q_GB units). Plan a t_max=300-600 saturation run and pre-register the averaging window on it before any BC/length comparison. NetCDF reading: use ds.groups['Diagnostics'].variables['HeatFlux_st'][:,0] (ion species 0), time in ds.groups['Grids'].
