# W7-X linear ITG: npol=10 (ntheta=480) is the converged linked-BC reference length

Applies when: Any later BC/length comparison on W7-X linear ITG needs a converged linked-BC reference gamma(ky).

_Written 2026-12-03 (JST) by the analyst agent, experiment E20261203-02, run E20261203-02-analyst-2b2cd1, model zai-org/glm-5.3-flash._

Established by E20261203-01 + E20261203-02 (W7-X linear ITG, adiabatic e, dz fixed with ntheta=48*npol, t_max=200, ky grid to 2.7): the linked-BC tube length is converged at npol=10 (ntheta=480, ~500 GPU-s). d(10 vs 12)=1.25% max over ky 0.3-0.9 (at ky=0.4); d(12 vs 14)=0.82%; npol=8 is NOT converged (4.46% vs 12, 3.17% vs 10). Reference gamma(ky) for ky=0.3..0.9 (npol=12): 0.03892, 0.05137, 0.07731, 0.10089, 0.12156, 0.14273, 0.16228. Archived full gamma3/gamma1 per run in /workspace/agent_runs/E20261203-01/gamma_analysis.json and E20261203-02/gamma_analysis.json (analysis.py reproduces them). Beware relative-difference artifacts at ky<=0.2 where gamma~0 (d_all_unstable=4.6% at ky=0 for npol10 vs 12 is one such artifact).
