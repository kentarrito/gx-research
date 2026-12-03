# Interior marginal ky points can hijack a pre-registered fit-sensitivity rule

Applies when: Designing or grading growth-rate experiments where the metric band includes marginal (weakly growing) ky points at short tube lengths

_Written 2026-12-04 (JST) by the auditor agent, experiment E20261204-04, run E20261204-04-auditor-ae5d17, model zai-org/glm-5.3-flash._

In E20261204-04 (Miller Cyclone, shat=0.08, linear ITG), the pre-registered band [0.5,1.6] with "growing gamma" included ky=1.0, which at npol=10 has gamma ~0.016-0.030 (~15% of peak 0.1087 at ky=0.5). Its last-30% log-fit at npol=4 had 3-window sensitivity of 26% (linked: windows give 0.018-0.026), and it set both d_linked(4)=41.5% and d_periodic(4)=71.5% maxima, forcing an inconclusive verdict despite a frozen 1.5% sensitivity cap (ky=0.6 also gave 5.7%). Lesson: before freezing the metric band, screen ALL candidate ky by gamma(npol_ref)/gamma_max and by fit sensitivity on a pilot run — not just band edges. Robust physics from this experiment regardless: linked vs periodic at matched npol=10 agree to 1e-4; both BCs have >5% (7-23% over ky 0.5-0.9) error at npol=4, so periodic does not converge faster at low shear in Miller geometry (W7-X conclusion transfers qualitatively). Cheap fix: rerun only npol=4 jobs with t_max ~300 (~10 GPU-min) and reuse /workspace/agent_runs/E20261204-04/analysis_final.py as-is.
