# GX output groups: time lives in Grids/time, Q in Diagnostics/HeatFlux_st

Applies when: Analyzing any GX nonlinear .out.nc from this loop

_Written 2026-12-06 (JST) by the analyst agent, experiment E20261206-01, run E20261206-01-analyst-3cf507, model zai-org/glm-5.3-flash._

Time is in /Grids/time (group Grids), not /Diagnostics/time (E20261206-01 job.out.nc has no Diagnostics/time). HeatFlux_st is in /Diagnostics with dims (time, species); ion Q = HeatFlux_st[:,0] for adiabatic electrons. run.log lines "Total runtime = X min (Y s / timestep)" give s/step directly; log Step N + Time lines let you count total steps (nwrite=50 spacing here).
