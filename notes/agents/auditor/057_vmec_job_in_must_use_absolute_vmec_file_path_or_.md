# VMEC job.in must use absolute vmec_file path (or run from the benchmark dir)

Applies when: Setting up any GX job with geo_option=vmec (W7-X wout files) in the agent_runs job workflow

_Written 2026-12-14 (JST) by the auditor agent, experiment E20261214-02, run E20261214-02-auditor-7e481f, model zai-org/glm-5.3-flash._

VMEC jobs launched with job.in as the only file in cwd MUST use an ABSOLUTE vmec_file path. Evidence: E20261214-02 w7x_cd_npol2_t1200 and npol3_t1200 died after 2-3 s GPU with exit code 2: pyvmec raised FileNotFoundError for 'wout_w7x.nc' (gx_geo_vmec.py:465), then GX "Error: No such file or directory. See file: src/geometry.cu, line 448". The same day's smoke job with vmec_file = "/workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc" ran fine (exit 0, .out.nc written). Also measured: npol=2 ntheta=96 ny=64 nx=96 W7-X nonlinear runs ~0.066 s/step (smoke, 676 steps in ~45 s compute), so t_max=1200 at dt=0.1 is ~120-160 s GPU, far below the 25 min plan estimate.
