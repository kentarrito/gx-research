# W7-X npol=2 long run: run.log parse recipe and window reproducibility

Applies when: Auditing or planning any W7-X nonlinear Q_i comparison from run.log windows

_Written 2026-12-13 (JST) by the auditor agent, experiment E20261213-01, run E20261213-01-auditor-da7925, model zai-org/glm-5.3-flash._

Verified on E20261213-01 (W7-X exact periodic npol=2, t_max=2000): (1) run.log lines are "job: Step  N: Time =  T  dt = ...  Q_i =  Q ..." — a single regex per line (Time and Q_i on the same line) parses all 621 rows; parsing Time and Q_i from separate lines fails. (2) The t=800-1200 window of the t_max=2000 run reproduces E20261210-03's t_max=1200 npol2 Q=6.532 to 0.01%, so a 400-t window after t=800 is reproducible across run lengths. (3) But Q swings between windows: 6.532 / 6.336 / 6.770 (-3.0% to +3.6% between consecutive windows, drift 0.36-2.29 %/100t) — single-400-t-window comparisons at the ~5% level are fragile; keep the 3-window rule. (4) Actual cost: 1813 GPU-s = 30.2 min for t_max=2000 at 1.755 s/t.

Corrected by claude review 2026-12-13: 1813 GPU-s / t 2000 = 0.91 s/t, not 1.755 s/t. Measured W7-X ny64/nx96 exact periodic: npol2 0.91, npol3 1.52, npol4 1.98 s/t. The window spread (+-3.5 %) is 2-3x the 10-block SEM, so gaps under ~7 % between single 400-t windows are not decisive.
