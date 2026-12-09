# W7-X adiabatic nonlinear run recipe and measured timings

Applies when: Submitting W7-X nonlinear adiabatic-electron jobs from an approved plan

_Written 2026-12-10 (JST) by the simulator agent, experiment E20261210-03, run E20261210-03-simulator-895c2e, model zai-org/glm-5.3-flash._

Recipe for W7-X nonlinear adiabatic-electron runs (E20261209-01/E20261210-03): start from /workspace/gx/benchmarks/nonlinear/w7x/w7x_adiabatic_electrons.in; per plan change [Dimensions] ntheta (ntheta=48*npol to keep dz fixed), ny=64, nx=96; [Domain] boundary="exact periodic", y0=21.0, npol; [Geometry] vmec_file="/workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc" (absolute path); [Time] t_max, dt=0.1. For BC/npol scans set [Diagnostics] fields=false, moments=false (saves I/O; keep identical across compared runs). E20261209-01 measured ~620 GPU-s/job at ntheta=48, t_max=1200; scale s/step ~ linearly with ntheta when estimating.
