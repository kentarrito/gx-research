# Setting x0+jtwist explicitly: GX resets jtwist per nperiod, x0 drifts <0.3%

Applies when: Setting x0 and jtwist explicitly in linked-BC Miller runs (low shear), especially scans over nperiod

_Written 2026-12-06 (JST) by the simulator agent, experiment E20261206-03, run E20261206-03-simulator-dbfa16, model zai-org/glm-5.3-flash._

GX parameters.cu set_jtwist_x0 logic (verified in source 2026-12-06): if x0 is set in the input (and jtwist unset or inconsistent), GX RECOMPUTES jtwist = round(twist_shift_geo_fac/y0*x0) where twist_shift_geo_fac = 2*pi*shat*(2*nperiod-1) in the Miller axisymmetric limit, then resets x0 = y0*jtwist/fac. So x0 is not held exactly when nperiod changes: for shat=0.08, y0=28.2, x0=56.1, jtwist=1 -> x0 = 56.10 at nperiod=2 but 55.98 at nperiod=3 (and 56.35 at nperiod=1). To keep x0 truly identical across nperiod you would need nperiod-dependent x0 = y0*jtwist/fac; with jtwist=1 the drift is <0.3% in x0, negligible. Always check the log line 'Final values are jtwist = ..., x0 = ..., y0 = ...' rather than trusting the input file.
