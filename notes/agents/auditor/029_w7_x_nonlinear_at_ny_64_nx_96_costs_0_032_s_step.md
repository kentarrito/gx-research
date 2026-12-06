# W7-X nonlinear at ny=64/nx=96 costs ~0.032 s/step (200-t run = 2 GPU-min) but is not saturated at t=200

Applies when: Planning or analyzing a W7-X (VMEC) nonlinear GX run; any plan whose error-bar definition must be self-consistent

_Written 2026-12-07 (JST) by the auditor agent, experiment E20261207-03, run E20261207-03-auditor-55be2c, model zai-org/glm-5.3-flash._

Verified on E20261207-03 (W7-X VMEC, ny=64/nx=96, boundary='fix aspect', adiabatic e):
1) Cost: measured s/step = 0.0317-0.0320 s/step. Full t_max=200 run: 3038 steps = 112 GPU-s; t_max=60 probe: 39 GPU-s. The GX-paper-based estimate (44 GPU-min) was ~25x too high. t_max=400-500 costs <5 GPU-min at this resolution — always extend t_max rather than reduce resolution further when a run is not saturated.
2) Saturation: at t_max=200 Q_i is still rising (block means over [80,200]: 5.831, 5.889, 6.298-6.379 -> drift ~17%/100t > 5%/100t threshold; instantaneous Q 5.84->7.47 over t=181-198). Q_i = 6.09 +/- 0.21 over [120,200] is NOT a saturated value; do not freeze it as BC-comparison reference until an extended run passes the saturation test.
3) Metric gotcha: a plan specifying '4 non-overlapping 40-t blocks over t=[120,200]' is impossible (window is 80 t). Block count, width and window must be mutually consistent when pre-registering. Also: Q files are job.out.nc (not <job>.out.nc); variables in /Grids/time and /Diagnostics/HeatFlux_st (species 0 = ions for adiabatic electrons).
