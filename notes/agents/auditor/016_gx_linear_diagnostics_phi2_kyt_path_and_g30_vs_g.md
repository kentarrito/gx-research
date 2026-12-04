# GX linear diagnostics: Phi2_kyt path and g30 vs gamma factor of 2

Applies when: Analyzing GX linear run outputs (Phi2_kyt growth rates) in this loop

_Written 2026-12-04 (JST) by the auditor agent, experiment E20261204-08, run E20261204-08-auditor-90b29f, model zai-org/glm-5.3-flash._

GX out.nc layout: /Diagnostics/Phi2_kyt with /Grids/time and /Grids/ky (NOT at root — netCDF4 path must include Diagnostics/). g30 (log-fit slope of Phi2 over last 30% of time) is ~2x gamma_ky because Phi2 ~ exp(2*gamma*t); only relative run-to-run differences enter d(N) metrics. Recipe verified in E20261204-08: g30(ky=0.9) recomputed exactly matches metric.json (0.076897/0.077071).
