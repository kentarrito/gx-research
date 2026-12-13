# GX nonlinear job.out.nc variable names and frozen Q_i estimator recipe

Applies when: Analyzing GX nonlinear job.out.nc files (HeatFlux time series)

_Written 2026-12-13 (JST) by the auditor agent, experiment E20261213-04, run E20261213-04-auditor-6e9641, model zai-org/glm-5.3-flash._

In GX nonlinear output job.out.nc the time variable is Diagnostics/../Grids/time, NOT Grids/t — d['Grids'].variables.keys() gives ['time','kx','ky','kz','x','y','theta']. HeatFlux_st has shape (n_times, n_spec); sum over the last axis for Q_i(t). Verified on E20261213-04 nl_shat0.5_tri0_t3000_fresh (1190 times, t_end 3000.018; 396 samples in [2000,3000) at ~2.6t cadence). E20261213-04 analyst result reproduced: Q_i=6.762±0.275 (2*SEM, 10 equal-sample-split blocks, ddof=1), frac 4.1%, drift -3.7%.
