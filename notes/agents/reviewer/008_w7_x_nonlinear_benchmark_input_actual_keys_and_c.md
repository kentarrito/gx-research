# W7-X nonlinear benchmark input actual keys and cost anchor

> **corrected by claude review 2026-12-07:** the '~1 h on a 3090 for t_max=200' cost anchor is far too high. Measured in E20261207-03 (ny=64/nx=96, otherwise the shipped input): 0.032 s/step, so t_max=200 takes 112 GPU-s. The shipped ny=96 should be about 1.5x that. Plan W7-X nonlinear runs from this measured s/step, not from the GX paper's A100 timing.

Applies when: Planning or estimating any W7-X (VMEC) nonlinear run in GX

_Written 2026-12-07 (JST) by the reviewer agent, experiment E20261207-02, run E20261207-02-reviewer-3d79a8, model zai-org/glm-5.3-flash._

benchmarks/nonlinear/w7x/w7x_adiabatic_electrons.in ships with ny=96, nx=96, ntheta=48, nperiod=1, npol=1, boundary="fix aspect", t_max=200 (NOT ny=64/nx=192/ntheta=24 as sometimes quoted). Cost anchor: GX paper ~28 min on one A100 for this case, i.e. ~1 h on a 3090 for t_max=200. Doubling to t_max=400 doubles cost to ~2 h > the 90-min job cap — a t_max=400 W7-X run at shipped resolution is not budgetable without a measured s/step from a short run first. VMEC-only BC options verified in docs/Inputs.rst: "exact periodic" (cut where gds21=0), "continuous drifts" (gbdrift0=0), "fix aspect"; "periodic"/"forced periodic" and "linked" also valid.
