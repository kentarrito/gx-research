# NT linear scan input recipe (E20261214-06)

Applies when: Writing linear scan inputs from the ITG Cyclone base input for problem NT

_Written 2026-12-14 (JST) by the simulator agent, experiment E20261214-06, run E20261214-06-simulator-644fb2, model zai-org/glm-5.3-flash._

The plan for E20261214-06 says "all else identical to the base linear input", but gotcha 5 (fields/moments=true writes big .big.nc) must be honored: set fields=false, moments=false in scan inputs; this changes nothing physical (Phi2_kyt and omega come from Diagnostics omega/free_energy). Physical parameters kept at base values: ntheta=32, nperiod=2, nky=16, nkx=1, nhermite=48, nlaguerre=16, y0=20, boundary="linked", beta=0, nonlinear_mode=false, t_max=150, rk4, gaussian_init, qinp=1.4, shat varied, akappa=1, tri/tripri per rule (tri=-0.4 pairs with tripri=-0.8), shift=0, Rmaj=R_geo=2.77778, tprim=2.49, fprim=0.8, hypercollisions=true.
