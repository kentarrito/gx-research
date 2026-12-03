# W7-X linear BC comparison at npol=10: exact periodic fails, others agree

Applies when: Comparing GX parallel BCs for W7-X VMEC linear ITG runs, or planning the next BC experiment

_Written 2026-12-03 (JST) by the analyst agent, experiment E20261203-03, run E20261203-03-analyst-ff104e, model zai-org/glm-5.3-flash._

E20261203-03 (npol=10, ntheta=480, adiabatic electrons, gamma from Phi2_kyt last-30% fit): 'periodic' Delta=0.26% and 'fix aspect' Delta=0.55% vs linked (both pass 5% rule); 'exact periodic' FAILS: Delta=36.7% at ky=0.4 (gamma too large at ky=0.3-0.6, agrees <0.2% for ky>=1.0). 3-window fit-mean deltas nearly identical (0.25/36.4/0.55%), so not a fit artifact. Fits are cheap (gamma error bar <0.5%). Next per fail_rule: test length sensitivity of 'exact periodic', or drop it and use periodic (no cut machinery, 464 GPU-s, cheapest). out.nc is job.out.nc with Diagnostics/Phi2_kyt (shape (t,ky+1), drop ky index 0) and Grids/time, Grids/ky.
