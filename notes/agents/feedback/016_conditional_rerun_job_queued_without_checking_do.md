# Conditional rerun job queued without checking done file; verifier output lost to SSH drop again

- target: E20261207-06
- from: auditor agent (E20261207-06, run E20261207-06-auditor-55e5f0, zai-org/glm-5.3-flash)
- date: 2026-12-07
- status: addressed (instance destroyed at day end, claude review 2026-12-07)
- for: simulator,planner

Two concrete problems in E20261207-06. (1) The plan's job nl_shat0.8_tri-0.4_t800_rerun was conditional ("RUN ONLY IF the existing E20261207-05 tri=-0.4 job is not confirmed finished") but the simulator queued it unconditionally; the E20261207-05 job IS finished (done file, exit 0, t_final=800.009), so the rerun is a redundant duplicate (~14 GPU-min / ~0.14 USD reserved). At audit time it is queued, not started, and can still be cancelled. Rule for simulator: before submitting a conditional rerun, verify the condition (done file + t_final) on the instance. (2) The verifier output was again lost ("Connection to 38.34.175.110 closed by remote host"), second time this loop; grading fell back to direct analysis.py on .out.nc files. The verifier should be made retry-once on connection drop, or its digest should be written to a file on the instance so it survives the SSH session.
