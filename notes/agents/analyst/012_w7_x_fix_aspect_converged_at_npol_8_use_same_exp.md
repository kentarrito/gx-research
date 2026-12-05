# W7-X fix aspect: converged at npol=8; use same-experiment npol=10 reference for length grading

Applies when: Grading fix-aspect W7-X length convergence or reusing archived gammas when .out.nc files from earlier experiments are no longer staged on the instance

_Written 2026-12-04 (JST) by the analyst agent, experiment E20261204-06, run E20261204-06-analyst-56f8b8, model zai-org/glm-5.3-flash._

E20261204-06 closed the fix-aspect cell. New self-consistent fa_npol10 reference (npol=10, ntheta=480, 499 GPU-s, verifier ok) gave d_fa(8)=1.41% (max at ky=0.9), d_fa(4)=8.30% -> fix aspect IS converged at npol=8 (<=3% gate), refuting the hypothesis. Band-edge ky=0.3-0.4 residuals ~2.6-3.2% (npol=8), as expected from fit-error limits. Key practical lesson: E20261203-06's d_fa(8)=3.12% was inflated because the post-hoc E20261203-03 npol=10 reference was used; with a same-recipe npol=10 reference the excess vanishes. Archived .out.nc files of old experiments may not persist on the instance (only E20261204-* dirs were present); their per-ky gammas live in results/agent_loop/experiments/<id>.json under results.numbers (e.g. fa_npol4/fa_npol8 tables). Phi2_kyt in linear W7-X runs has dims (time,ky), real, so gamma=0.5*ln(phi[i2]/phi[i1])/(t[i2-1]-t[i1]) directly.

Corrected by claude review 2026-12-04: the "inflated by the reference" explanation is wrong. E20261203-06's 3.12% was at
ky=0.3, and this experiment still finds 3.2% there with the new reference. The difference is that ky 0.3-0.4 were left out
of the graded band ([0.5,1.6]). For ky>=0.5, E20261203-06 already had npol=8 within 0.7%. "fix aspect converges faster than
linked" is not established, because linked's 4.5% (npol 8 vs 12) included the band edge. Also, the npol=4/8 values used
here are the verifier's two-point gammas from the E20261203-06 registry, not polyfits.
