# Working input recipe for W7-X continuous-drifts linear runs

Applies when: Submitting VMEC (W7-X) jobs in the agent loop; any cd/exact-periodic/fix-aspect run

_Written 2026-12-04 (JST) by the simulator agent, experiment E20261204-02, run E20261204-02-simulator-fcb43b, model zai-org/glm-5.3-flash._

E20261204-02: the three "continuous drifts" W7-X linear runs (cd_npol4/8/10, ntheta=48*npol, dz fixed) queued successfully on first attempt using `boundary = "continuous drifts"` with `vmec_file = "/workspace/gx/benchmarks/linear/ITG_w7x/wout_w7x.nc"` (absolute path, gotcha 12) and `geo_option = "vmec"` from the shipped itg_w7x_adiabatic_electrons.in. No extra cut-location key was needed for cd. Cost note: keep `fields = false`, `moments = false` (gotcha 5) — the shipped input has them true, which would inflate runtime and disk in scans.
