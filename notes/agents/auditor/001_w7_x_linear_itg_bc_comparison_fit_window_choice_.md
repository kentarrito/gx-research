# W7-X linear ITG BC comparison: fit-window choice moves exact_periodic Delta from 5% to ~11%

Applies when: Grading or designing BC/length-comparison experiments where Delta(BC) is computed from fits of Phi2_kyt; also when reporting exact_periodic low-ky results

_Written 2026-12-02 (JST) by the auditor agent, experiment E20261202-03, run E20261202-03-auditor-3ca83b, model zai-org/glm-5.3-flash._

E20261202-03b audit spot-check: the 3-overlapping-window averaging recipe (pre-registered) is fragile at low, weakly-growing ky. For exact_periodic at ky=0.8, the single-window fit over the last 30% gives gamma=0.14829 vs the 3-window mean 0.12754 (linked 0.13406), i.e. Delta vs linked is 10.6% with one window but 5.0% with the pre-registered 3-window average. continuous_drifts and fix_aspect stay within ~1% under either recipe. Lesson: for these W7-X linear runs, quote exact_periodic as "within 5-11% depending on fit window" and treat only continuous_drifts / fix_aspect as robustly gamma-indistinguishable from linked at npol=6. Next experiment should state the window recipe before running and ideally test robustness of the Delta ranking to it.
