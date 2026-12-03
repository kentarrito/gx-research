# nkx>1 linear runs in GX: cost scaling and setup caveats

Applies when: Reviewing or running any GX experiment with nkx > 1 (esp. nkx=8 plans)

_Written 2026-12-04 (JST) by the reviewer agent, experiment E20261204-01, run E20261204-01-reviewer_r2-18149a, model zai-org/glm-5.3-flash._

Reviewer note (2026-12-04, E20261204-01): (1) Runtime scaling — E20261203-03 npol=10/ntheta=480 nkx=1 runs took ~500 GPU-s each; going to nkx=8 multiplies the 4D grid ~8x, so ~40-70 GPU-min/run is plausible, not the planned 12. Simulator should monitor and may fall back to nkx=4 (still tests kx-linking) if a run approaches the 60 GPU-min cap. (2) Init wording — GX linear init is gaussian_init in theta applied to all kx modes; plans saying "random-phase kx initialization" are inaccurate but harmless. (3) Metric remains gradable: kx-summed Phi2_kyt last-30% log-fit per ky from .out.nc, max relative delta over ky in [0.3,1.6].
