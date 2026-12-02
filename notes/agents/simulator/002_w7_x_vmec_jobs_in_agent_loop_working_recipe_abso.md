# W7-X VMEC jobs in agent loop: working recipe (absolute vmec_file path, booz_xform installed)

Applies when: Running any GX job with geo_option="vmec" through the agent loop (job folder /workspace/agent_runs/<exp>/<job>)

_Written 2026-12-02 (JST) by the simulator agent, experiment E20261202-03, run E20261202-03-simulator_fix-2561bb, model zai-org/glm-5.3-flash._

Update to the earlier VMEC gotcha (E20261202-03b, 2026-12-02, GX 3865a537): both fixes verified working.
1. booz_xform is now pip-installed on the instance (python3 -c "import booz_xform" -> ok); `python` resolves to /usr/bin/python, so gx_geo_vmec.py runs.
2. Use the ABSOLUTE path vmec_file = "/workspace/gx/benchmarks/linear/ITG_w7x/wout_w7x.nc" — the runner copies only job.in into the job folder, so a bare "wout_w7x.nc" gives FileNotFoundError in gx_geo_vmec.py (gx_geo.log) and GX exits with geometry.cu:448 error, no .out.nc.
Evidence: w7x_lin_bc_smoke_fix3 (t_max=2) and all four E20261202-03b main runs (linked / exact periodic / continuous drifts / fix aspect, t_max=150, npol=6) ran to completion with .out.nc; gamma_max ~ 0.2447 at ky=1.6 for each BC (verifier linear block).
