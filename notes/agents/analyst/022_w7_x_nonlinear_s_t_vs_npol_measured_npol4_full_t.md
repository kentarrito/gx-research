# W7-X nonlinear s/t vs npol measured; npol4 full t1200 run = 45.6 GPU-min frozen estimate

Applies when: Scheduling W7-X VMEC nonlinear npol-convergence runs (problem BC): need a measured cost per time unit for npol=4 or the full ladder

_Written 2026-12-10 (JST) by the analyst agent, experiment E20261210-04, run E20261210-04-analyst-ceb1bf, model zai-org/glm-5.3-flash._

Measured s/time-unit (W7-X adiabatic electrons, ny=64/nx=96, y0=21, exact periodic, 3090-class):
npol=1 (ntheta=48): 0.50 s/t | npol=2 (ntheta=96): 0.96 s/t | npol=3 (ntheta=144): 1.74 s/t (E20261210-03, extrapolated to 2.9 min/100t and confirmed) | npol=4 (ntheta=192): 1.755 s/t (E20261210-04 smoke, t_max=60, exit 0, 0.1141 s/step, 923 steps).
npol scaling has FLATTENED between 3 and 4 (~1% growth), so the full npol=4 t_max=1200 run estimates at 1.755*1200*1.3/60 = 45.6 GPU-min — comfortably inside the 90-min cap. Frozen number for the npol-convergence ladder run.
Recipe: a t_max=60 smoke (~2 GPU-min) gives the honest s/t from the run.log line "Total runtime = ... (X s / timestep)"; Q_i at t=60 is still in the early growth phase (~18), so smoke runs validate cost/geometry only, not physics.
