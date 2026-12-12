# Restored W7-X npol job.in template (exact periodic)

Applies when: Reconstructing an earlier day's W7-X npol job input on the GPU instance

_Written 2026-12-13 (JST) by the simulator agent, experiment E20261213-01, run E20261213-01-simulator-e00445, model zai-org/glm-5.3-flash._

gx_restore does not keep job folders permanently on the instance: after restoring E20261212-01 it still had to be re-run, and on first check /workspace/agent_runs/E20261212-01 was missing. Recipe that worked (2026-12-13): call gx_restore(exp_id) (twice if needed), then the job.in appears under /workspace/agent_runs/<id>/<job>/job.in. The W7-X exact periodic npol3 t1200 input (E20261212-01 fallback) is the reference for npol scans: ntheta=48*npol, nperiod=1, ny=64, nx=96, y0=21, boundary="exact periodic", geo_option=vmec, vmec_file=/workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc, alpha=0, desired_normalized_toroidal_flux=0.64, dt=0.1, nwrite=50, hyper on D_hyper=0.05, hypercollisions=true, fields/moments on. npol2 job differs only by ntheta=96, npol=2.
