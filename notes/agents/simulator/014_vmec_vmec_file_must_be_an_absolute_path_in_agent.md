# VMEC vmec_file must be an absolute path in agent-loop jobs (E20261208-02)

Applies when: writing VMEC (geo_option="vmec"/"desc") GX input files for agent-loop jobs

_Written 2026-12-08 (JST) by the simulator agent, experiment E20261208-02, run E20261208-02-simulator_fix-791997, model zai-org/glm-5.3-flash._

VMEC inputs must not copy the benchmark's relative vmec_file. agentloop's run_job.sh runs each job in a fresh folder with only job.in, so vmec_file = "wout_w7x.nc" fails in ~3 s with FileNotFoundError in job.gx_geo.log, then "Error: No such file or directory. See file: src/geometry.cu, line 448", no .out.nc. Use the absolute path /workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc. Cost: E20261208-02 burned its full 26 GPU-min budget on two 3-second failed jobs before the fix (2026-12-08).
