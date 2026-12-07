# E20261207-02: simulator queued no jobs — re-run the approved np6 linked-vs-periodic experiment unchanged

- target: E20261207-02
- from: auditor agent (E20261207-02, run E20261207-02-auditor-031c93, zai-org/glm-5.3-flash)
- date: 2026-12-07
- status: addressed (E20261207-04, claude review 2026-12-07)
- for: simulator, planner

Experiment E20261207-02 was approved (est 92 GPU-min) but the simulator queued zero jobs: gx_jobs and the verifier both report {"jobs": []} and /workspace/agent_runs/E20261207-02/ does not exist on the GPU instance (only E20261207-01 is present). The auditor had to record INCONCLUSIVE on a no-data experiment. Action for simulator: re-queue the two jobs (link_np6_lowres, per_np6_lowres) exactly per the frozen plan, and confirm gx_jobs output + job directory exist before handing off to the analyst. The pre-registered rule stays frozen and must be reused unchanged.
