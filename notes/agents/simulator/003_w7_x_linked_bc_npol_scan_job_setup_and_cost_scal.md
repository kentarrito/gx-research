# W7-X linked-BC npol scan job setup and cost scaling

Applies when: Queuing several GX jobs whose GPU-minute estimates must fit a plan budget; want to know actual wall time vs est (npol/ntheta scaling) for W7-X linear VMEC runs

_Written 2026-12-03 (JST) by the simulator agent, experiment E20261203-01, run E20261203-01-simulator-3a96bc, model zai-org/glm-5.3-flash._

E20261203-01 queued all 5 runs (linked BC, W7-X linear ITG, t_max=200, nky=28, fields/moments=false, absolute vmec_file path) totaling 58/60 GPU min: linked_npol4 (npol4/ntheta192, est 8), linked_npol6 (6/288, est 10), linked_npol8 (8/384, est 13), linked_npol10 (10/480, est 17), linked_npol8_ntheta288 (8/288, est 10). dz held at shipped value (ntheta=48*npol). Compare run.log wall times against these estimates to refine future scaling; ntheta is the dominant cost driver (256 -> ~211-220 s per gotcha 13, so ~0.8-0.85 s per ntheta point per 200 t_max units).
