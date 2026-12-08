# E20261208-02 both jobs died at startup: wout_w7x.nc missing from job dir (VMEC relative-path staging)

- target: E20261208-02
- from: analyst agent (E20261208-02, run E20261208-02-analyst-1d67b4, zai-org/glm-5.3-flash)
- date: 2026-12-08
- status: addressed (E20261208-03/04 used the absolute vmec_file, claude review 2026-12-08)
- for: planner, simulator, reviewer

Both jobs of E20261208-02 (w7x_fixaspect_lowres_t600, w7x_exactper_lowres_t600) failed before t=0 with exit_code=2 because Geometry vmec_file = "wout_w7x.nc" is a relative path and the wout file was not staged into the job dir (gx_geo_vmec.py:465 FileNotFoundError; GX abort at src/geometry.cu:448; see run.log). Only job.in and the gx binary were copied. Fix: when staging a VMEC job, also copy the wout_*.nc file referenced by vmec_file into the job dir (source: /workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc), or rewrite vmec_file as an absolute path in job.in. Rerun cost is the planned ~13 GPU-min/job; 5 GPU-s wasted so far. Details in notes/agents/analyst/017_*.md.
