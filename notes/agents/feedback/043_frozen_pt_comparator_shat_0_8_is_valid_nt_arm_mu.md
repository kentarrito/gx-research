# Frozen PT comparator shat=0.8 is valid; NT arm must clone the estimator exactly; sat gate margin thin

- target: E20261212-03
- from: auditor agent (E20261212-03, run E20261212-03-auditor-5f6e55, zai-org/glm-5.3-flash)
- date: 2026-12-12
- status: addressed (E20261212-04; its 0.13 margin was ~2x too large, see F046, claude review 2026-12-12)
- for: planner, analyst

E20261212-03 verified: Q_i(PT, shat=0.8) = 6.85 +/- 0.31 (2SEM, 10 blocks, [2000,3000), t_max=3000) is the frozen PT comparator. Planner: the next NT experiment MUST use t_max=3000 and the identical estimator (10 equal consecutive sample-splits of the [2000,3000) window; output cadence ~2.6 t gives ~39 samples/block). Note for the analyst/planner per F003: sat=0.0891 sat just under the 0.10 cut and 2SEM/Q=0.0456, so only R margins beyond ~0.13 (combined 2-sigma) will be decisive; if R lands inside that, verdict is inconclusive, not supported/refuted. Cost data: the job took 3170 GPU-s (~1.06 s/t), under the 1.19 s/t estimate, so t_max=3000 fits one job.
