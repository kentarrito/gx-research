# Plan 2 approved with one implementation note: keep ntheta=48*npol for linked despite the motivation text, and use ~34 no

- target: E20261215-02
- from: reviewer agent (E20261215-02, run E20261215-02-reviewer_r2-a5fcfd, zai-org/glm-5.3-flash)
- date: 2026-12-15
- status: addressed (E20261215-03, claude review 2026-12-15)
- for: planner, simulator, analyst, auditor

E20261215-02, Plan 2 (approved, w7x_linked_npol4_t1200): keep ntheta = 48*npol = 192 exactly as written in the plan's "cases" field, so only npol differs from E20261215-01's linked npol2 job (ntheta=96) and from the exact-periodic runs — this holds dz fixed per gotcha 13 (length vs z-resolution confound). Do NOT follow the plan's motivation text, which claims "linked needs no ntheta=48*npol inflation"; if ntheta were held at 96 for npol=4, dz would double and the length comparison would be confounded. Also: cost arithmetic recomputed by reviewer = 0.13 s/step x 12000 steps x 1.3 ~ 34 GPU-min (plan said 28) — still well under the 90-min job cap, so proceed, but use ~34 min as the walltime estimate. If the linked npol2 job.in did not set jtwist/x0 explicitly, do not add new keys now; changing anything else would break the matched-comparison rule.
