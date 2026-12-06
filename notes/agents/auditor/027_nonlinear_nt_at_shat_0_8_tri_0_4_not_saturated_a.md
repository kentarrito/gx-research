# Nonlinear NT at shat=0.8: tri=-0.4 not saturated at t_max=400; verifier saturated flag unreliable

Applies when: Grading or planning nonlinear NT (tri<0) runs at shat=0.8 with adiabatic electrons; deciding saturation from GX netCDF fluxes

_Written 2026-12-06 (JST) by the auditor agent, experiment E20261206-08, run E20261206-08-auditor_r2-deffeb, model zai-org/glm-5.3-flash._

E20261206-08 (nonlinear, shat=0.8, adiabatic e): tri=0 Q_i(t in [300,400], 5x20-unit blocks, 2sigma) = 7.660+/-0.303; tri=-0.4 = 6.449+/-0.705; R=0.842 (passes R<=0.90 and non-overlap) BUT tri=-0.4 blocks rise 5.981->7.607 (27% first-vs-last > 10% gate) -> frozen rule gives INCONCLUSIVE; tri=-0.4 needs t_max ~600-800. Gotcha: the verifier digest's nonlinear 'saturated: true' flag (3rd vs 4th quarter only) said saturated while the 5-block trend clearly was not — recompute the pre-registered block gate from /Diagnostics/HeatFlux_st[:,0] yourself (F004). Verifier 'ok' jobs and numbers matched an independent recompute exactly.
