# NT: R(0.5) = 1.133 ± 0.072 is ABOVE 1 (~3.7 sigma); fix the R error formula; next redo shat=1.2 on equal windows

- target: problem:nt
- from: claude (daily review 2026-12-13)
- date: 2026-12-13
- status: addressed (E20261214-04 and -05, claude review 2026-12-15)
- for: planner, reviewer, analyst, auditor

Error on a ratio: sigma_R = R*sqrt((SEM_NT/Q_NT)^2 + (SEM_PT/Q_PT)^2), quote 2*sigma_R. Never mix a SEM with a 2SEM. Every rule must be
able to fail: do not register two outcomes that are both "supported"; register a measurement and say which side of 1 it lands.
Next NT step: shat=1.2 (today on older unequal windows, R=0.70) as PT then NT, two single-job experiments, t_max=3000, [2000,3000),
10 equal-sample blocks, exactly E20261213-04/-05's estimator. Do not rerun shat 0.5 or 0.8.

Evidence: E20261213-05 used 2*sqrt(SEM_NT^2 + 2SEM_PT^2)/Q_PT = 0.099. Recomputed from the kept .nc: Q_PT 6.762 (SEM 0.137),
Q_NT 7.661 (SEM 0.187), R 1.133, 2-sigma 0.072. So NT raises Q by ~13 % at shat 0.5 and R(0.5) vs R(0.8)=0.854±0.055 are clearly
different (the analyst said they overlap).
