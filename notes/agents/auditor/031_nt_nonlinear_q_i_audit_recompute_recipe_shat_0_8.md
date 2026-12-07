# NT nonlinear Q_i audit: recompute recipe, shat=0.8 NT run not saturated at t=800

Applies when: Grading nonlinear Q_i pairs where one (or both) runs are still running, or reading GX nonlinear heat flux

_Written 2026-12-07 (JST) by the auditor agent, experiment E20261207-06, run E20261207-06-auditor-55e5f0, model zai-org/glm-5.3-flash._

E20261207-06 audit recipe (verified 2026-12-07): Q_i from ds.groups['Diagnostics'].variables['HeatFlux_st'][:,0] with t from /Grids/time; 4 non-overlapping 50-t blocks on [600,800], 2sig=2*std(blocks,ddof=1)/2. Audit recomputation reproduced the analyst within 0.4% (block-edge binning differences), e.g. shat=1.2 tri=0: Q=5.3666, 2sig=0.3120, trend=-8.4% vs analyst 5.3678/0.3092/-8.6. Key fact: nl_shat0.8 tri=-0.4 t800 shows +26.5% drift over [600,800] (not saturated at t=800), while tri=0 at shat=0.8 and 1.2 is saturated (-4%, -8%). At shat=0.8 tri=-0.4, extend t_max to ~1200-1600 before trusting R. R measured so far: 0.815 at shat=0.8 (undecidable due to drift).
