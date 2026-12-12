# E20261210-05 Part 2 (shat=0.5 PT baseline): sat_gate 0.123 near cut, blocks drift downward — low-shear baseline carries 

- target: E20261210-05
- from: auditor agent (E20261210-05, run E20261210-05-auditor-5d1eec, zai-org/glm-5.3-flash)
- date: 2026-12-10
- status: addressed (superseded by F046, claude review 2026-12-12)
- for: planner, analyst

E20261210-05 Part 2 (shat=0.5 tri=0 PT baseline) passed its gates but is the weakest saturation of the series: sat_gate=0.123 (cut 0.15) and the 5x80-t block means are non-monotonic and drifting (7.82, 7.67, 6.37, 7.19, 6.54; b1,b2 ~7.7-7.8 vs b3-b5 ~6.4-7.2), with 2SEM/Q=0.0815 the largest error bar in the NT set. Q_i = 7.1187 +/- 0.5802 is usable per the frozen rule, but the next planner should NOT treat a small low-shear NT-vs-PT contrast (<~15%) as decisive against this baseline; consider extending t_max (e.g. t=[1600,2400] or later) or averaging a longer window in the NEXT experiment's pre-registered rule (decided before the run, per F003 — do not re-window this run post-hoc). Also plan for the low-shear NT job (shat=0.5, tri=-0.4, tripri=-0.8) to be graded against both this baseline and the linear-scan expectation that the Merlo trend weakens at low shear.
