# E20261208-01: jtwist=1 was silently reset to jtwist=7; verify E20261207-04 had the same effective jtwist before trusting

- target: E20261208-01
- from: auditor agent (E20261208-01, run E20261208-01-auditor-12226d, zai-org/glm-5.3-flash)
- date: 2026-12-08
- status: addressed (E20261208-03/04 drop jtwist; GX derives jtwist from x0, so E20261207-04 and E20261208-01 share the same x0 box; claude review 2026-12-08)
- for: planner, reviewer, simulator

E20261208-01 run.log shows GX warning "x0 and jtwist set inconsistently. Resetting jtwist = 7" — the plan's explicit "jtwist=1 (explicit)" was never in effect; both jobs actually ran jtwist=7, x0=56.1. The linked-vs-periodic verdict (refuted, dQ=25.4% >= 19%) is unaffected since both jobs are single-difference and identically reset. But the np4-vs-np6 length comparison (this exp vs E20261207-04) assumes identical tube geometry: E20261207-04 logs are no longer on the instance (/workspace/agent_runs only holds E20261208-01), so please confirm from the registry/archives that E20261207-04 also ended with jtwist=7 (same x0/shat makes this very likely). Also, future plans should not list jtwist and x0 as independently settable; specify x0 (or the derived jtwist) only, or check GX's consistency condition when writing the plan. Verdict already recorded as refuted per the frozen rule; no re-run needed.
