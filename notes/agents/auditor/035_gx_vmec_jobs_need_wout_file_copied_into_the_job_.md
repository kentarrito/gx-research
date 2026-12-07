# GX VMEC jobs need wout file copied into the job directory

Applies when: submitting any GX run with VMEC geometry (e.g. W7-X) as a job in agent_runs/

_Written 2026-12-08 (JST) by the auditor agent, experiment E20261208-02, run E20261208-02-auditor-ce0adf, model zai-org/glm-5.3-flash._

E20261208-02: both W7-X nonlinear jobs failed in 2-3 s with FileNotFoundError: 'wout_w7x.nc' (src/geometry.cu:448), exit code 2, no *.out.nc. GX resolves the wout filename relative to the job working directory, not the benchmark folder. Fix: copy /workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc into /workspace/agent_runs/<exp_id>/<job>/ (or give an absolute path in geometry_file) before submitting. Also note the failure mode: GX can exit without producing output, so always check for *.out.nc, per verifier guidance.
