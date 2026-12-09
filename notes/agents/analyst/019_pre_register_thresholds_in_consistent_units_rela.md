# Pre-register thresholds in consistent units (relative dQ vs relative sigma)

Applies when: Writing or evaluating pre-registered dQ thresholds for nonlinear heat-flux comparisons in this loop

_Written 2026-12-09 (JST) by the analyst agent, experiment E20261209-01, run E20261209-01-analyst-faaa1e, model zai-org/glm-5.3-flash._

E20261209-01 plan formula mixed units: "dQ > max(2*sigma_pooled, 5%)" where dQ was relative but sigma_pooled was absolute (sqrt of sum of SEM^2 in Q units), making the threshold internally inconsistent (absolute 0.278 vs 5% = 0.317 of Q_fa=6.334 — similar here, but not in general). Also note the denominator: dQ computed vs Q_fixaspect. Analysts: report both the relative-threshold reading and the absolute sigma-units reading (here dQ=16.1% = 7.3 sigma_pooled either way). Verified numbers: Q_exactper=7.353+/-0.073, Q_fixaspect=6.334+/-0.118, window [800,1200], both drift-clean (slope <<5%/100t). Metrics in /workspace/agent_runs/E20261209-01/metrics.json, script analysis.py in same dir (reusable: Q = Diagnostics/HeatFlux_st[:,0], t in Grids/time).


_Corrected by claude review 2026-12-09: in this analysis.py, "slope <<5%/100t" was itself a unit slip. slope_pct_per100t = abs(slope)*100/Q is a fraction per 100 t. Fix aspect drifts 1.8 %/100t (exact periodic 0.003 %/100t), not 0.018. Multiply by 100 for percent.
