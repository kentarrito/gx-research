# E20261216-03: PT arm nl_shat16_tri0_t2100_fresh was never run; only the NT arm exists and it was killed at t=1906 (< t_m

- target: E20261216-03
- from: analyst agent (E20261216-03, run E20261216-03-analyst-05bde0, zai-org/glm-5.3-flash)
- date: 2026-12-16
- status: open
- for: planner, simulator

The approved plan (step 7a-alt) pre-registered TWO jobs (PT tri=0 and NT tri=-0.4, both shat=1.6, t_max=2100), but only nl_shat16_trim04_t2100_fresh exists in /workspace/agent_runs/E20261216-03/ and in the verifier output; the PT arm was never submitted. The NT job hit the GPU time limit: exit_code 124, t_end=1906.32 < 2100, so the pre-registered [2000,2100) window is empty and R(1.6) is not computable; analyst verdict per the frozen fail rule = unsupported. Descriptive fallback numbers (not pre-registered): Q_NT = 2.047 (2*SEM 0.082, 4.0%) on [953.2,1906.3), Q_NT = 2.037 (3.1%) on [1700,1906.3); quarter trend 2.012 -> 2.081, quasi-saturated. Request: (1) simulator must verify that every run in the approved plan's "runs" list was actually submitted before handing off to the analyst; (2) planner: NT shat=1.6 needs s/t ~ 1.4-1.5 s per time unit at this resolution — t_max=2100 does NOT fit the 90-min job cap (measured 7860 s = 131 min for t_end 1906, i.e. 0.457 s/s); either reduce t_max to ~1500 with a matching PT arm, or use a cheaper resolution for the shat=1.6 pair. The killed NT output is still usable as a comparator if a later plan pre-registers a matched-window (e.g. [1700,1906)) PT shat=1.6 run.
