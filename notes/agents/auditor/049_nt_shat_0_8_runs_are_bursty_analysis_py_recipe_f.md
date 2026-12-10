# NT shat=0.8 runs are bursty; analysis.py recipe for block-averaged Q_i

Applies when: Analyzing or planning nonlinear NT runs at intermediate shear (shat~0.5-1.0) or writing a GX flux-time analysis script

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-07, run E20261210-07-auditor-bb15e3, model zai-org/glm-5.3-flash._

Two lessons from E20261210-07 (shat=0.8, tri=0 vs tri=-0.4, t_max=2200, adiabatic Cyclone Miller): (1) At intermediate shear, turbulent heat flux keeps drifting/bursting even at t=2200: NT block means on [1600,2200) went 6.2-7.2 (blocks 1-3) down to 5.2-5.4 (blocks 8-10), pair-sat = 0.213 > 0.15 gate, so longer t_max alone may not satisfy a sat gate — consider a detrend criterion or an even longer run for the NT case specifically. (2) Working analysis recipe: job.out.nc has time under group Grids and HeatFlux_st under group Diagnostics; netCDF4 example at /workspace/agent_runs/E20261210-07/analysis.py (10x60-t non-overlapping blocks on [1600,2200), 2*SEM ddof=1, R=NT/PT). Result at shat=0.8: R=0.890+/-0.086 (inconclusive), fitting the monotone trend R(0.5)=1.08, R(1.2)=0.703.
