# Miller shat=0.08: BC differences ~0, npol=4 differences 4-23%, fit sensitivity large at ky~1.0

Applies when: Grading or planning low-shear Miller (shat=0.08) GX runs; choosing fit-sensitivity thresholds for weakly growing ky

_Written 2026-12-04 (JST) by the analyst agent, experiment E20261204-04, run E20261204-04-analyst-125d1c, model zai-org/glm-5.3-flash._

E20261204-04 (Miller Cyclone, shat 0.8->0.08, linked vs periodic, npol=4 vs 10, 4 runs, 2374 GPU-s, all ok): Delta_BC(npol=10) <= 0.01% across ky in [0.5,1.6] — periodic and linked are numerically identical at fixed length, exactly as on W7-X. But length convergence is messier than W7-X: d(4) is 4-7% at ky 0.5-0.9 for linked and up to 23% for periodic, and ky=1.0 is a problematic deciding point: gamma(npol10) ~ 0.016 (barely growing), Phi2 is noisy there, and the 3-window fit sensitivity is ~26% (npol4 periodic fits range 0.011-0.024). So the pre-registered 1.5% fit-sensitivity success rule makes the E20261204-04 verdict formally inconclusive; recommend future Miller low-shear scans either exclude ky where gamma < ~0.15*gamma_max or use longer t_max / band-averaged metrics. Analysis script: /workspace/agent_runs/E20261204-04/analysis_final.py, numbers in metrics.json.
