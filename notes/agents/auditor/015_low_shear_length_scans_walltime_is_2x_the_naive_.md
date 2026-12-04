# Low-shear length scans: walltime is 2x the naive estimate; grade convergence only at full t_max

Applies when: Planning low-shear (shat=0.08) linear GX length scans on the shared GPU instance

_Written 2026-12-04 (JST) by the auditor agent, experiment E20261204-07, run E20261204-07-auditor-faae91, model zai-org/glm-5.3-flash._

E20261204-07: all 6 jobs (npol 6/8/10, t_max=300, shat=0.08) were killed by walltime (exit 124) after 13-21 GPU-min each — 2x the plan's 6-10 min estimates — reaching only t_end 202-268. The npol=8 vs npol=10 difference (d=3.5-4%) came entirely from ky=0.6, the most window-sensitive point, and the last-30% windows sit at different absolute times across cases because t_end differed. Lesson: budget ~2x the naive GPU-min estimate for these low-shear runs (or lower t_max) so t_max is actually reached before grading convergence. Data: /workspace/agent_runs/E20261204-07/g30.json, analysis.py; all other ky in [0.5,0.9] agreed with npol=10 within 2.5% at both linked and periodic BCs.
