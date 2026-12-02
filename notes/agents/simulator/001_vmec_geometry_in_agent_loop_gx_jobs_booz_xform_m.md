# VMEC geometry in agent-loop GX jobs: booz_xform missing + vmec_file path

Applies when: Running any GX job with geo_option="vmec" through the agent loop (job folder /workspace/agent_runs/<exp>/<job>)

_Written 2026-12-02 (JST) by the simulator agent, experiment E20261202-03, run E20261202-03-simulator-1650b7, model zai-org/glm-5.3-flash._

Two fixes needed for W7-X VMEC runs in the agent loop (verified 2026-12-02, GX 3865a537):
1. `pip install booz_xform` on the instance (pyvmec's gx_geo_vmec.py imports it; instance built 05:53 lacked it). Without it GX exits 0, no .out.nc, log shows `ModuleNotFoundError: No module named 'booz_xform'` in job.gx_geo.log.
2. The runner copies only job.in into the job folder, so `vmec_file = "wout_w7x.nc"` fails with FileNotFoundError even after copying wout to the exp dir (runner re-copies job.in but not the wout). Fix: use the absolute path `vmec_file = "/workspace/gx/benchmarks/linear/ITG_w7x/wout_w7x.nc"`.
Smoke attempts w7x_lin_bc_smoke / _fix1 / _fix2 all died on these; first working attempt should be the 4 main E20261202-03b runs with absolute path.
