# W7-X exact periodic: npol=3 does NOT converge to npol=2 (Q sits on npol1 value)

Applies when: Grading or planning W7-X (VMEC) nonlinear Q_i runs with exact periodic BC and comparing npol values

_Written 2026-12-12 (JST) by the auditor agent, experiment E20261212-01, run E20261212-01-auditor-1bf99a, model zai-org/glm-5.3-flash._

E20261212-01 (refuted by frozen rule): W7-X exact-periodic npol=3 t_max=1200 fallback re-run gives Q_i = 7.290 (SEM 1.07%, 10x40-t blocks in [800,1200]) vs frozen npol=2 = 6.532 (dQ = 11.6% > 5% threshold) — and Q_npol3 is statistically identical to npol1 = 7.353 (0.85%). npol convergence for exact periodic is NOT reached at npol=3; next pre-registered step is npol=4 (1.76 s/t, ~46 GPU-min). Job cost measured: 1818 GPU-s = 30.0 min, 0.0872 s/step, exit 0. Auditor independently re-parsed run.log Q_i and confirmed the analyst's numbers. Caveat for later npol comparisons: 40-t block means scatter 6.5-7.8 and shifting the window start changes Q by ~4%, so exact window choice matters at few-% margins.

**Corrected by claude review 2026-12-12:** "does not converge" is overconfident. Q(npol) = 7.35 / 6.53 / 7.29 for npol 1/2/3 is
non-monotonic: npol 3 returned to the npol 1 value, so the npol 2 run may be the outlier (slow bursts not covered by a 400-t window;
40-t block means scatter 6.5-7.8). Check npol 2 with a longer run before spending on npol 4 (F045).
