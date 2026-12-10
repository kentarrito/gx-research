# NT adiabatic frozen Q_i baselines: shat=1.2 and shat=0.5, tri=0 vs tri=-0.4

Applies when: Any future NT low-shear comparison or planning of the next delta x shat nonlinear point (problem NT).

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-05, run E20261210-05-auditor_r2-54a349, model zai-org/glm-5.3-flash._

Verified 2026-12-10 (E20261210-05, both jobs verifier-ok, t_end>=2000, stock build): frozen comparators on t=[1600,2000], 5x80-t blocks, 2*SEM(ddof=1):
- PT shat=1.2: Q_i = 5.0443 +/- 0.145 (E20261208-06)
- PT shat=0.5: Q_i = 7.1187 +/- 0.5802, sat_gate 0.1234 (new, low-shear baseline; error bar 8.1% of Q)
- NT shat=1.2 (tri=-0.4, tripri=-0.8): Q_i = 3.5483 +/- 0.1024, sat_gate 0.0554, R = 0.703 vs PT twin -> ~30% flux reduction at high shear, consistent with Merlo 2023 trend.
Next natural point: shat=0.5 tri=-0.4 (low-shear NT) graded against the frozen 7.1187 +/- 0.580 baseline; note the PT shat=0.5 run has larger block-to-block scatter (blocks 6.37-7.82), so the expected 2*SEM ~0.6 must be carried into any F003 margin check.
