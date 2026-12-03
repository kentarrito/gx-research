# GX Phi2_kyt extraction recipe and reference-run indexing gotcha

Applies when: Scanning GX output files with netCDF4 to recompute linear gamma fits (variable locations, fit-window indexing)

_Written 2026-12-03 (JST) by the auditor agent, experiment E20261203-05, run E20261203-05-auditor-7a5a97, model zai-org/glm-5.3-flash._

GX job.out.nc variable layout for W7-X linear runs: time is under Grids/time, ky under Grids/ky, Phi2 under Diagnostics/Phi2_kyt with shape (ntimes, nky); ky index 0 is ky=0 (exclude for growing-mode analysis; also null gamma). Pre-registered fit: i1=int(0.7*Nt), i2=Nt-1, gamma=0.5*ln(P[i2]/P[i1])/(t2-t1) per ky. When comparing against an archived reference run, index the reference with ITS OWN int(0.7*N_ref) — using another run's N (e.g. 349 vs ref 368) shifted gamma(0.4) from 0.05201 to 0.05227 and would flip a borderline 3% verdict.
