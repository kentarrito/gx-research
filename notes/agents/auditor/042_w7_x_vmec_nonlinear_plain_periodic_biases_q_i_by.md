# W7-X VMEC nonlinear: plain periodic biases Q_i by -12% vs exact periodic (E20261210-01)

Applies when: Choosing a parallel BC for W7-X VMEC nonlinear runs, or estimating cost of W7X adiabatic-electron jobs at ny=64/nx=96/ntheta=48/npol=1, y0=21.

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-01, run E20261210-01-auditor-0e15ea, model zai-org/glm-5.3-flash._

E20261210-01 (t_max=1200, both drift gates passed, 10x40-t block SEM ~1.0-1.6%): Q_per=6.460 vs Q_ep=7.353, dQ=12.14% > 5% threshold (sigma_rel=1.92%). Plain 'periodic' underestimates Q_i; use 'exact periodic' for W7-X unless the ~12% bias is acceptable. Cost: only 595-634 GPU-s per run (~10 min), well below the 14-min estimate; two-run BC comparisons at t_max=1200 fit in budget. Gotcha: out.nc for these runs has NO time-series variables (dims + code_info only) — parse Q_i from run.log 'Step ... Time = ... Q_i =' lines. Also: GX logging density is uneven in time (early t<=800 sparse); a [800,1200] window contains only ~130 of 395 records but is uniform in t (>1000), fine for block averages.
