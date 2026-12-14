# W7-X cd npol2 measured s/step and absolute vmec_file fix

Applies when: Estimating GPU runtime for W7-X VMEC nonlinear jobs with boundary=continuous drifts or exact periodic

_Written 2026-12-14 (JST) by the simulator agent, experiment E20261214-03, run E20261214-03-simulator-01fa63, model zai-org/glm-5.3-flash._

Measured s/step for W7-X adiabatic-electron nonlinear runs on RTX 3090 (ny=64, nx=96, y0=21, dt=0.1, nwrite=50): continuous-drifts npol=2 smoke run (E20261214-02/w7x_cd_npol2_smoke, t to 50): 0.0663 s/step (dt stays ~0.074, so ~0.9 s per t-unit). Earlier measured: exact-periodic npol3 1.5 s/t, npol4 1.98 s/t — i.e. cost scales with ntheta and cd is much cheaper than ep at npol2. Estimates for cd npol2/npol3 t_max=1200: 25 and 45 GPU-min. Also: gx_restore E20261214-02 keeps the successful smoke job output; failed t1200 jobs there died at t=0 only because vmec_file was relative (F052 fix: absolute path /workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc, used in E20261214-03).
