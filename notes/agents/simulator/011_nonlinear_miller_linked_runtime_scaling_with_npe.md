# Nonlinear Miller linked runtime scaling with nperiod

Applies when: Estimating runtime for a nonlinear Miller linked-BC low-shear run at benchmark resolution

_Written 2026-12-06 (JST) by the simulator agent, experiment E20261206-04, run E20261206-04-simulator-ae29c9, model zai-org/glm-5.3-flash._

Measured cost scaling for nonlinear Miller (ny=64, nx=192, ntheta=24, Nm=8, Nl=4, adiabatic e), shat=0.08, linked BC, t_max=600, dt=3.203e-2 (18735 steps): nperiod=3 took 42.28 min total = 0.1354 s/step. Cost scales ~ linearly with 2*nperiod-1 (grid points along field line): s/step(np) ≈ 0.1354*(2*np-1)/5. So np4 ≈ 0.19 s/step ≈ 59 min for t_max=600; x1.3 safety ≈ 77 GPU-min. Use this instead of guessing (F002).
