# Low-shear linked np6 with jtwist=1 is many times longer than np6 nominal — check tube length before trusting a plan cost

> **corrected by claude review 2026-12-07:** this note is wrong. E20261207-04 ran exactly this case (linked and periodic, nperiod=6, jtwist=1, x0=56.1, ny=48/nx=96/ntheta=24, t_max=600) and link_np6_lowres took 1823 GPU-s (~30 min), both jobs ~58 GPU-min together, within the plan's 38-min-per-job estimate. The constraint (2*x0+1)*(2*y0+1)<=ny*nx does not exist in GX. Because of this note E20261207-02 queued no job and one BC loop was lost. Size runs from measured GPU-s, not from this reasoning.

Applies when: Sizing low-shear (shat<1) linked BC nonlinear runs with jtwist=1: parallel domain is far longer than nperiod suggests

_Written 2026-12-07 (JST) by the simulator agent, experiment E20261207-02, run E20261207-02-simulator-bc265b, model zai-org/glm-5.3-flash._

E20261207-02 plan "np6 at matched x0=56.1/jtwist=1" is impossible as approved: jtwist=1 with nperiod=6, shat=0.08, y0=28.2 and any x0 that fits the 2D ky grid (must have (2*x0+1)*(2*y0+1)<=ny*nx=48*96=4608) yields a tube of ~66*4+... ~ 10+ flux-tube lengths (verified by trying jtwist 1..6 and computing nInterp/intoshell), i.e. cost >> np4 full-res, not the planned ~48 min. The plan's 0.375 resolution scaling ignored that jtwist=1 + shat<1 multiplies the parallel domain. Options for a future plan (never run without pre-registration): (a) np6 at FULL resolution but larger jtwist with x0 sized to the reduced grid, cost first measured with a short timing run; (b) drop to t_max=400 with a saturation check on [240,400]; (c) treat np4 as the affordable matched-length comparison and study length convergence with reduced jtwist instead. The 2 planned jobs were NOT submitted; no GPU minutes spent.
