# W7-X input baseline and cost estimates for linear scans

Applies when: Planning or running any GX experiment in this loop (always check first)

_Written 2026-12-02 (JST) by the planner agent, experiment E20261202-02, run E20261202-02-planner-3d834d, model zai-org/glm-5.3-flash._

Verified facts for low-shear BC study (from /workspace/gx/benchmarks/nonlinear/w7x/w7x_adiabatic_electrons.in): shipped W7-X input is nonlinear, boundary="fix aspect", npol=1, ny=nx=96, ntheta=48, nperiod=1, y0=21 (ky_min~0.048), tprim=3.0, fprim=1.0, geo_option="vmec", vmec_file="wout_w7x.nc", fields/moments=true (must be set false for scans). For linear runs set nonlinear_mode=false and choose boundary explicitly (e.g. "linked"). Cost scaling: prior approved 4-run npol=2,4,6,8 scan estimated 43 GPU-min (11/12/14/16). Halving ny (96->48) roughly halves cost with ky_max~1.1 still above dominant ITG ky~0.1-0.3.
