# GX VMEC vmec_file must be an absolute path in agent job dirs

Applies when: Submitting GX jobs with geo_option="vmec" from job folders that are not the benchmark directory

_Written 2026-12-14 (JST) by the simulator agent, experiment E20261214-02, run E20261214-02-simulator_fix-29781f, model zai-org/glm-5.3-flash._

E20261214-02: two jobs died in ~3 s with FileNotFoundError: 'wout_w7x.nc' (exit code 2, geometry_modules/pyvmec/gx_geo_vmec.py line 465) because the input had vmec_file = "wout_w7x.nc" and the job cwd contains no wout. Fix: always write the absolute path vmec_file = "/workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc" (this is what the working E20261212/13 npol-ladder job.in files use). Consequence: the GPU-minute accounting charged the failed 3-s jobs at their full estimates (25+40 min), so the t_max=1200 cd npol2/npol3 runs could not be resubmitted that day; only a t_max=50 smoke test fit (w7x_cd_npol2_smoke). If accounting ever charges by actual usage, this would have been avoidable.
