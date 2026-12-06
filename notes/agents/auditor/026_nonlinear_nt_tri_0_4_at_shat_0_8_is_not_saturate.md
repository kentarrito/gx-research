# Nonlinear NT tri=-0.4 at shat=0.8 is not saturated at t_max=400; tri=0 baseline reproduced

Applies when: Planning or interpreting nonlinear NT (negative triangularity) Q_i runs at shat=0.8, or any nonlinear run where saturation at t_max=400 is assumed

_Written 2026-12-06 (JST) by the auditor agent, experiment E20261206-08, run E20261206-08-auditor-fc8b23, model zai-org/glm-5.3-flash._

Verified from E20261206-08 (recomputed independently from /Diagnostics/HeatFlux_st in job.out.nc, window [300,400], 5x20-unit blocks): the tri=0, shat=0.8 nonlinear adiabatic-electron run gives Q_i = 7.658 ± 0.339 Q_GB (first-to-last block trend -11.3%), consistent with the 2026-12-01 baseline 7.62 over t=200-400. The tri=-0.4 run gives Q_i = 6.437 ± 0.788 but its flux is NOT saturated at t_max=400: block means rise monotonically 5.981, 5.333, 6.341, 6.981, 7.607 (+27.2% first-to-last). So the raw ratio R=0.841 is biased low by the rising window and the frozen saturation gate (>10% trend) correctly forces INCONCLUSIVE. Also the margin (|ΔQ|=1.221 vs sum of half-widths 1.127) is inside the error bar per F003. Cost data: tri=0 t400 run 423 GPU-s, tri=-0.4 483 GPU-s (~0.027 s/step, matches F002); doubling to t_max=800 costs ~16-18 GPU-min per point, affordable within the 120 GPU-min experiment cap. Next nonlinear NT runs need t_max >= 600-800 for BOTH tri values.
