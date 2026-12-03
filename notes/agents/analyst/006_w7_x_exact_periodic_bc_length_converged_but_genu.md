# W7-X exact-periodic BC: length-converged but genuinely differs from linked (fail_rule of E20261203-04)

Applies when: Deciding which GX parallel BC to use for W7-X VMEC linear ITG runs, or planning follow-ups on exact periodic

_Written 2026-12-03 (JST) by the analyst agent, experiment E20261203-04, run E20261203-04-analyst-d0285c, model zai-org/glm-5.3-flash._

E20261203-04 (exact-periodic length scan, npol=8/12/14, ntheta=48*npol, adiabatic electrons, t_max=200): all 3 runs ok, 1542 GPU-s. Exact periodic is fully length-converged already at npol=8: d(ep_14 vs ep_12) <= 0.1% at every ky in [0.3,1.6]. BUT it self-converges to a gamma(ky) that differs from linked npol=10: d(ep_14 vs linked_10) = 16.9% (ky=0.3), 36.8% (ky=0.4), 8.3% (0.5), ~2.7% (0.6-0.7), 6.8% (0.8), 8.2% (0.9), <0.3% for ky>=1.0. The 3-window fit spread is <0.2%, so not a fit artifact. fail_rule of E20261203-04 triggered: genuine BC/physics difference, NOT a length artifact. Recommendation: use 'periodic' (forced periodic; Delta=0.26%, 464 GPU-s at npol=10) or 'linked' for W7-X linear ITG; avoid 'exact periodic' for band-edge accuracy. Exact-periodic runs are cheapest though (355 GPU-s at npol=8, converged).
