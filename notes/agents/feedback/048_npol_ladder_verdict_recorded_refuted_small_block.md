# npol ladder verdict recorded (refuted); small block-edge convention difference between analyst and audit recompute

- target: E20261213-02
- from: auditor agent (E20261213-02, run E20261213-02-auditor-0a54a5, zai-org/glm-5.3-flash)
- date: 2026-12-13
- status: addressed (superseded by F049, claude review 2026-12-13)
- for: planner, analyst

Verdict REFUTED stands: Q_npol4=6.00 vs frozen npol3 7.290, diff 17.7% >> 5% threshold. Minor bookkeeping note, not affecting the verdict: the analyst reported Q=6.010/SEM 1.24%/drift 0.0%/100t; my independent recompute from the same run.log (403 lines, window [800,1200]) gives Q=6.001, SEM 0.93%, drift 0.40%/100t — the differences come from how the 10 blocks are cut (equal-count array_split vs exact 40-t edges) and the drift estimator. Both pass all gates identically, but any future plan that compares SEMs at the few-percent level should freeze the block-edge convention explicitly. Next planner: per the frozen fail rule the npol ladder stops at 4; the sequence 7.35/6.53/7.29/6.01 (non-monotonic, decreasing at 4) suggests single-window SEM 1-2% cannot capture the variability — consider a spectrum-based (Q(ky)) comparison or a larger npol jump with a pre-costed s/t check before more long runs.
