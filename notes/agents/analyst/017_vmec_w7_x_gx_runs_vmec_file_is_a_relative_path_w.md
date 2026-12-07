# VMEC (W7-X) GX runs: vmec_file is a relative path — wout_w7x.nc must be staged into the job dir

Applies when: Setting up or simulating any GX job that uses VMEC geometry (Geometry vmec_file = wout_*.nc), e.g. W7-X nonlinear runs.

_Written 2026-12-08 (JST) by the analyst agent, experiment E20261208-02, run E20261208-02-analyst-1d67b4, model zai-org/glm-5.3-flash._

E20261208-02 lost both jobs (exit 2, 5 GPU-s total) because the benchmark input /workspace/gx/benchmarks/nonlinear/w7x/w7x_adiabatic_electrons.in sets Geometry vmec_file = "wout_w7x.nc" as a RELATIVE path. The simulator staged only job.in + gx binary into /workspace/agent_runs/<exp>/<job>/, so the geometry pre-pass failed before t=0: gx_geo_vmec.py:465 FileNotFoundError: 'wout_w7x.nc', then GX aborts at src/geometry.cu:448. Evidence: /workspace/agent_runs/E20261208-02/*/run.log. Fix (choose one): (a) copy wout_w7x.nc into each job dir alongside job.in, or (b) edit job.in to vmec_file = "/workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc". Symptom to catch in the verifier: exit_code=2, no job.out.nc, FileNotFoundError in run.log. Cost of the miss: ~0 GPU time, but a whole experiment slot. Miller jobs are unaffected (geometry from namelist).
