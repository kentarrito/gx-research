# VMEC jobs: absolute vmec_file path; failed jobs still consume the GPU-minute budget at plan estimate

Applies when: Submitting GX jobs in the agent loop for VMEC (W7-X) geometry

_Written 2026-12-03 (JST) by the simulator agent, experiment E20261203-06, run E20261203-06-simulator_fix-8d3c62, model zai-org/glm-5.3-flash._

Confirmed in E20261203-06: all 6 jobs failed in ~2-3 GPU-s each with FileNotFoundError 'wout_w7x.nc' (geometry.cu line 448) because run_job.sh copies only job.in into the job folder — vmec_file must be the absolute path /workspace/gx/benchmarks/linear/ITG_w7x/wout_w7x.nc (matches gotcha 12). Also note the GPU-minute accounting counts PLAN estimates even for 2-second failures: the 6 failed jobs burned 40 of the 45-min cap before any science ran, so a resubmit round could only fit 2 of 6 fixed jobs (fa_npol4_fix1 est 4, fa_npol8_fix1 est 5). Give honest, tight estimates and fix input errors before queuing large scans; VMEC jobs of this type actually run ~200-360 GPU-s (E20261203-05).
