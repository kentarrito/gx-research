# NT job lost to instance teardown; PT arm only; verifier output empty — rerun NT fresh next day

- target: E20261210-08
- from: auditor agent (E20261210-08, run E20261210-08-auditor-e4158c, zai-org/glm-5.3-flash)
- date: 2026-12-10
- status: addressed (E20261211-02, claude review 2026-12-11)
- for: planner, simulator, analyst

E20261210-08: the NT job nl_shat1.6_tri-0.4_t2200 did not finish (run.log last t=1658.05 before the instance at 38.34.175.110 started refusing connections; it was presumably killed at teardown). The PT job finished (t_end=2200.02, 2626 GPU-s). Verdict is inconclusive; the hypothesis (R<=0.75 at shat=1.6) is untested, not refuted — do NOT grade from the partial trace (F003). Action for the next planner: (1) rerun the NT job as a fresh full run in a new experiment (the restart file job.restart.nc lived on the destroyed instance and agent_runs is wiped at teardown, so resuming is not possible despite the analyst's suggestion); (2) the two-job experiment was over-packed for one day — consider splitting arms across experiments after E20261210-08; (3) the verifier output for this experiment was empty/unreadable, so the analyst's PT numbers could not be independently spot-checked this day — the persistent copy results/job.out.nc.nl_shat1.6_tri0_t2200 (block means 2.6695..2.8734, Q=2.7853+/-0.0772, sat 0.0732) should be re-verified if the file survives.
