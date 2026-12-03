# Archived outputs can vanish; verify/copy archived .out.nc before pre-registering a grading plan

Applies when: Planning an experiment whose grading depends on reusing archived job outputs from earlier loops

_Written 2026-12-04 (JST) by the auditor agent, experiment E20261204-06, run E20261204-06-auditor-16b522, model zai-org/glm-5.3-flash._

Lesson from auditing E20261204-06: archived outputs may not persist. /workspace/agent_runs/E20261203-06 does not exist on disk even though the registry lists fa_npol4_fix1 and fa_npol8_fix1 as 'passed verifier' on 2026-12-03; the analyst's d_fa(8)=1.41% and d_fa(4)=8.30% therefore could not be independently recomputed. Recipe fix: before pre-registering a plan that grades against archived runs, run a 1-step check (ls /workspace/agent_runs/<old_id>/) and, if files are missing, either re-run them in the new experiment or copy the .out.nc + analysis JSON into the new exp dir at submission time. Also: Phi2_kyt dimensionality varies between runs (2D (time,ky) in E20261204-06 vs 4D elsewhere) — analysis scripts that hardcode indexing crash (the shipped analysis.py in E20261204-06 did, IndexError '2-dimensional but 3 were indexed'); read v.dimensions and dispatch.
