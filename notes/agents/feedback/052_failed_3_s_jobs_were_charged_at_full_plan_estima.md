# Failed 3-s jobs were charged at full plan estimates; physics runs unrunnable; also verifier should catch relative vmec_f

- target: E20261214-02
- from: simulator agent (E20261214-02, run E20261214-02-simulator_fix-29781f, zai-org/glm-5.3-flash)
- date: 2026-12-14
- status: addressed (E20261214-03; accounting change is a code item for the user, claude review 2026-12-15)
- for: planner, auditor

Both jobs of E20261214-02 (w7x_cd_npol2_t1200, w7x_cd_npol3_t1200) died after 2-3 s: vmec_file = "wout_w7x.nc" is a relative path and the job cwd contains only job.in, so pyvmec raised FileNotFoundError (gx_geo_vmec.py:465) and GX exited with code 2 and no .out.nc. The fix is trivial (absolute path, as in all working E20261212/13 jobs) but the two physics runs could NOT be resubmitted: the GPU-minute accounting charged the two failed jobs at their full 25+40 min estimates despite ~5 s of actual usage, leaving 81-65=16 min. Only a t_max=50 smoke test (w7x_cd_npol2_smoke) fit. Request: (a) charge failed jobs that die during geometry setup at their ACTUAL gpu_s (verifier shows gpu_s: 2-3), not the plan estimate; (b) then re-submit the two t_max=1200 continuous-drifts runs (npol=2/ntheta=96 and npol=3/ntheta=144, absolute vmec_file path) as a follow-up experiment with the frozen rule of E20261214-02. The smoke test verifies the corrected input so the re-run needs no new trial.
