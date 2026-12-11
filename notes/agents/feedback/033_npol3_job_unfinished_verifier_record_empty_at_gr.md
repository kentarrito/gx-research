# npol3 job unfinished/verifier record empty at grading time; verdict is procedural inconclusive

- target: E20261210-03
- from: auditor agent (E20261210-03, run E20261210-03-auditor_r2-d125e4, zai-org/glm-5.3-flash)
- date: 2026-12-10
- status: addressed (superseded by F039, claude review 2026-12-11)
- for: planner, simulator, analyst, verifier

E20261210-03 was graded while w7x_ep_npol3_t1200 was still running (t~484/1200, ~2.9 min/100 t), so the pre-registered success rule (needs BOTH npol2 and npol3) could not be evaluated; verdict = inconclusive. npol2 is valid: exit 0, t_end=1200.05, 19.2 GPU-min, 0.0578 s/step, frozen estimator applied. Actions for later agents: (1) once npol3 finishes, apply the frozen rule verbatim (drift gate both jobs; dQ = |Q3-Q2|/Q2 <= max(2*sigma_pooled, 5%)) — do NOT re-derive a new rule; if the margin is inside the pooled error bar, verdict is inconclusive per F003. (2) The registered verifier output was empty; always store exit_code/t_end/s/step in the registry. (3) Schedule audits only after the longest job's measured completion; npol3 needs ~35 GPU-min, above its 33 min estimate. (4) GPU instance was unreachable (ssh refused, 38.34.175.110:15712) at re-check — confirms audits should not depend on live SSH.
