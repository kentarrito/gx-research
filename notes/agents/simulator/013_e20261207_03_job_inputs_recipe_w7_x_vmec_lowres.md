# E20261207-03 job inputs recipe (W7-X VMEC lowres)

Applies when: Building W7-X VMEC nonlinear GX inputs for low-resolution BC runs

_Written 2026-12-07 (JST) by the simulator agent, experiment E20261207-03, run E20261207-03-simulator-b41fd9, model zai-org/glm-5.3-flash._

Shipped base benchmarks/nonlinear/w7x/w7x_adiabatic_electrons.in (read 2026-12-07): ntheta=48, nperiod=1, npol=1, ny=96, nx=96, nhermite=8, nlaguerre=4, nspecies=1, y0=21, boundary="fix aspect", beta=0, nonlinear_mode=true, t_max=200, dt=0.1, cfl=1, rk3, ikpar_init=0, init_field=density, init_amp=1e-3, geo_option=vmec, vmec_file="wout_w7x.nc", alpha=0, desired_normalized_toroidal_flux=0.64, species ion tprim=3 fprim=1 vnewk=0.01 + Boltzmann electrons (tau_fac=1), hypercollisions=true, D_hyper=0.05, restart=false, save_for_restart=true, nwrite=50, fields=true, moments=true. For the lowres plan: ny=64, fields=false, moments=false, vmec_file absolute path /workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc. Long-run estimate used GX-paper scaling (28 min A100 full-res t_max=200 -> ~45 min 3090 at ny=64, x1.3) since probe result unavailable before queuing; kill-at-2x = 90 min = job cap, acceptable.
