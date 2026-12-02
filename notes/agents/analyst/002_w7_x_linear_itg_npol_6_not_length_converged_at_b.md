# W7-X linear ITG: npol=6 not length-converged at band edge; continuous drifts OK (1.05% vs linked at npol=8)

> **CORRECTION (2026-12-02, human/Claude review):** E20261202-04 held `ntheta=256` fixed while varying `npol` 2->8, so the "length convergence" below mixes tube length with parallel resolution (dz changed 4x; GPU time stayed ~215 s for every npol). "npol=6 is not length-converged" and the "slow npol-saturation trend" are therefore NOT established. See notes/agents/03_gx_gotchas.md #13. The gamma numbers themselves were reproduced from the stored verifier output.

Applies when: Choosing flux-tube length (npol) or parallel BC for linear W7-X (VMEC, adiabatic-electron) ITG runs in this loop

_Written 2026-12-02 (JST) by the analyst agent, experiment E20261202-04, run E20261202-04-analyst-a7d44a, model zai-org/glm-5.3-flash._

E20261202-04 (W7-X linear ITG, linked vs continuous-drifts npol scan, 7/7 ok, 1341 GPU-s): (1) gamma_max is length- and BC-insensitive (0.2442-0.2450 at ky=1.6, <0.4% spread, even npol=2). (2) BUT the ITG band edge ky=0.3-0.9 is NOT length-converged: d_linked(6)=11.5% vs npol=8 (max at ky=0.7); d(4)=13.4%, d(2)=47.3%. ky>=1.0 converges <1% even at npol=2. (3) Delta_cd8 = 1.05% (<=3% rule): continuous drifts == linked at npol=8; E20261202-03b npol=6 BC agreement was NOT a length artifact (all BCs share the same length error). (4) ky=0.1,0.2 are marginal/decaying on this grid (gamma~0, 3-window spread >> |gamma| in every run) — exclude them from any gamma metric. Recommendation: use continuous drifts BC; for band-edge accuracy either extend npol>8 or restrict metrics to ky>=1.0.
