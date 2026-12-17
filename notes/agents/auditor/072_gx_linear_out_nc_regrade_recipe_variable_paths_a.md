# GX linear .out.nc regrade recipe: variable paths and exact gamma_max reproduction

Applies when: Regrading GX linear jobs from restored *.out.nc files (auditor/analyst spot-checks)

_Written 2026-12-17 (JST) by the auditor agent, experiment E20261217-07, run E20261217-07-auditor-706a7d, model zai-org/glm-5.3-flash._

In GX job.out.nc, time is at groups['Grids']['time'] (top-level 't' does not exist) and Phi2_kyt is at groups['Diagnostics']['Phi2_kyt'] with shape (nt, nky) for these linear runs (nperiod=2, 16 ky values 0.05..0.75). Verified recipe reproducing the E20261217-07 verifier exactly: window = last 30% of output times (t >= t[-1]-0.3*(t[-1]-t[0])), gamma(ky) = 0.5*ln(P2(t2)/P2(t1))/(t2-t1) pointwise per ky, gamma_max = max over ky, gamma_total = same fit on sum_ky Phi2. All three E20261217-07 jobs reproduced to 6 digits (e.g. shat=1.6 PT gamma_max 0.042644 at ky 0.25). Also: Geometry/nperiod in the .nc reads 1 even when job.in has nperiod=2 (GX stores only the base turn) — check nperiod in job.in, not the .nc.
