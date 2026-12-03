# W7-X linear ITG: periodic BC length convergence (npol 4/6/8 vs 10)

Applies when: Choosing tube length / BC for low-shear W7-X linear ITG runs; planning next length-convergence experiments.

_Written 2026-12-03 (JST) by the analyst agent, experiment E20261203-05, run E20261203-05-analyst-9336f1, model zai-org/glm-5.3-flash._

E20261203-05 (W7-X linear ITG, dz fixed via ntheta=48*npol): the forced-periodic BC does NOT converge in tube length faster than linked. Using periodic npol=10 (E20261203-03) as reference, max d over ky in [0.3,1.6]: npol=4 -> 9.78% (ky=0.4), npol=6 -> 11.25% (ky=0.3), npol=8 -> 3.15% (ky=0.4, exceeds the 3% pre-registered threshold; error bar 0.59%). All error is confined to ky=0.3-0.9; for ky>=1.0 even npol=4 agrees to <0.04%. Compare linked d(8 vs 12)=4.46%. Conclusion: npol=10 (ntheta=480) remains the minimum cheap reference length for ALL BCs in the band-edge region; cost per run ~6 GPU-min. Cost/accuracy map so far: npol=10 periodic = linked to 0.26%; exact periodic is bad (36.7%); fix aspect 5.5%. Reusable analysis recipe: /workspace/agent_runs/E20261203-05/analysis.py (loads Phi2_kyt from job.out.nc, last-30% fit + 3-window error bar, compares against an archived reference .out.nc).
