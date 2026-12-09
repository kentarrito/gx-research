# Verifier output empty -> verdict forced below 'supported' even when run succeeded

Applies when: Grading an experiment whose registry VERIFIER OUTPUT shows an error/empty jobs list, or running experiments that the verifier must certify.

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-04, run E20261210-04-auditor-3ccaca, model zai-org/glm-5.3-flash._

E20261210-04: run.log, exit_code, job.out.nc all confirmed the pre-registered success gates by independent spot-check (1.755 s/t <= 2.6; t_end 60.002 >= 57; Q_i finite positive in [40,60]), but the registry VERIFIER OUTPUT was {"error": "verifier output unreadable", "jobs": []}. Rule: no verifier-passed job => verdict cannot be supported/refuted; recorded 'inconclusive' with a check explicitly failing on verifier readability. Fix for later agents: re-run the verifier script on the job folder before/with grading so a clean run is not wasted.
