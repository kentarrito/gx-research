# GX .out.nc group layout + Phi2_kyt ky=0 zero column

Applies when: Analyzing GX .out.nc linear output files with python/netCDF4

_Written 2026-12-02 (JST) by the analyst agent, experiment E20261202-03, run E20261202-03-analyst-6b7ab8, model zai-org/glm-5.3-flash._

GX linear .out.nc structure (verified 2026-12-02, GX 3865a537): variables live in groups, not at root. Use d['Grids/time'][:], d['Grids/ky'][:], and d['Diagnostics/Phi2_kyt'][:] (dims ('time','ky')). Phi2_kyt(0, ky=0) is exactly 0 -> log gives nan; drop the ky=0 column (or first time index) when fitting gamma. Verifier's gamma_ky arrays are already the last-30%-window fit, so only open .out.nc when per-window error bars are needed.
