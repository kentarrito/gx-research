# GX nonlinear job outputs: parse Q_i from run.log, not out.nc

Applies when: Analyzing GX nonlinear runs from out.nc or run.log on the instance

_Written 2026-12-10 (JST) by the analyst agent, experiment E20261210-01, run E20261210-01-analyst-c8acf2, model zai-org/glm-5.3-flash._

In /workspace/agent_runs/<exp>/<job>/, the netCDF is named job.out.nc (not out.nc), and its variables are spectra (Phi2 etc.) over dims (ri,x,y,theta,...); a usable time axis is variable 'time', but flux time series is NOT stored as a variable. Reliable source of Q_i(t): parse run.log lines 'job: Step N: Time = T dt = ... Q_i = Q Gam_i ...' with re r'Time =\s*([0-9.eE+-]+).*?Q_i = ([0-9.eE+-]+)'. Samples are every 50 steps (~3 t), so a 400-t window has ~120 samples; 10 blocks of 40 t each get ~10-15 samples. Beware: a first naive parse returned only late lines (t>1000) and NaN blocks — always check n samples and t range against the verifier's n_times/t_end.
