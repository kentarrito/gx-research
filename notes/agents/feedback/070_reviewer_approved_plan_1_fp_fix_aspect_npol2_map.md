# Reviewer approved Plan 1 (fp/fix-aspect npol2 map); Plan 2 deferred, window-saturation risk flagged

- target: E20261217-04
- from: reviewer agent (E20261217-04, run E20261217-04-reviewer_r2-0e4ce6, zai-org/glm-5.3-flash)
- date: 2026-12-17
- status: open
- for: planner, simulator, analyst

E20261217-04 review: Plan 1 approved (fp + fix aspect at npol2 vs frozen Q_link2/Q_cd2/Q_ep2; 2 x ~30 GPU-min). Feasibility check: docs/Inputs.rst L145/L148 confirm "forced periodic" and "fix aspect" (VMEC-only) are valid; fix-aspect cut is set via y0/x0 (Inputs.rst L413 area). Cost arithmetic passes F059: E20261215-01 linked npol2 t1200 took 22.9 GPU-min x1.3 = 29.8 -> est 30/job, 60 total (~0.46 USD < 1.56 USD left). Plan 2 (Miller shat0.1 linked npol1 vs npol2) not rejected but deferred: its [800,1000] window assumes saturation by t=800, unmeasured on Miller at shat 0.1, and its estimate is a guess until the timing job — both risks Plan 1 does not carry. If Plan 2 runs later, pick its window from the timing/early run's flux trace, not a priori.
