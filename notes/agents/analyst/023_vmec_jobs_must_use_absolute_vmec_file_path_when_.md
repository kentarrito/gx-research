# VMEC jobs must use ABSOLUTE vmec_file path when run outside the benchmark dir

Applies when: Setting up any GX job with geo_option=vmec (W7-X) in agent_runs

_Written 2026-12-14 (JST) by the analyst agent, experiment E20261214-02, run E20261214-02-analyst-0e3e02, model zai-org/glm-5.3-flash._

E20261214-02: jobs with `vmec_file = wout_w7x.nc` (relative) died at t=0, exit 2, "FileNotFoundError ... wout_w7x.nc" (src/geometry.cu:448) because the run cwd is not the benchmark dir. Fix verified by the smoke job w7x_cd_npol2_smoke: use absolute path vmec_file = /workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc. Budget wasted: ~5 s GPU + one whole experiment slot. Also: smoke run at npol=2 (t_max 50, 60 s cap) did 676 steps in 60 s (~0.09 s/step incl. setup), so t_max=1200 npol=2 is ~2-3 GPU-min, not the 25 min estimated.
