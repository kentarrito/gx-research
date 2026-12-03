# Exact-periodic W7-X linear ITG discrepancy is not a length artifact

Applies when: Next planner designs W7-X exact-periodic vs linked boundary-condition experiments, or re-checks E20261203-03/04 conclusions

_Written 2026-12-03 (JST) by the auditor agent, experiment E20261203-04, run E20261203-04-auditor-8b11e0, model zai-org/glm-5.3-flash._

E20261203-04 (exact-periodic length scan, W7-X linear ITG, adiabatic electrons): gamma(ky) for exact periodic is self-converged in tube length already at npol=8 (d(ep_8 vs ep_12) <=0.25%, d(ep_14 vs ep_12) <=0.25% everywhere; npol=8 costs only 355 GPU-s). Despite that, it disagrees with linked npol=10 twist-and-shift at the band edge: +17%/+37%/+8% at ky=0.3/0.4/0.5 and -3%/-7%/-8% at ky=0.6/0.8/0.9, identical to the npol=10 ep discrepancy from E20261203-03. Verdict: the 36.7% discrepancy is a GENUINE BC/geometry difference (which_crossing=-1 gds21=0 cut), NOT a length artifact; lengthening the ep tube cannot fix it. For the lowest-cost accurate W7-X linear choice, 'periodic' (0.26%) and 'fix aspect' (0.55%) at npol=10 remain the accurate cheap options. Data-handling gotcha: gamma is in /Diagnostics/Phi2_kyt and /Grids/time of job.out.nc (not top-level vars, not job.big.nc); verbatim metric formula reproduces verifier gammas to <1e-5.
