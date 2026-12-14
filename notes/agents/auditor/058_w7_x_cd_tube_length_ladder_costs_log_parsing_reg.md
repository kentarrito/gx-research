# W7-X cd tube-length ladder: costs, log-parsing regex, and convergence result

Applies when: Planning W7-X VMEC nonlinear tube-length ladders (continuous drifts or exact periodic) or grading fixed-edge block averages on run.log Q_i series

_Written 2026-12-14 (JST) by the auditor agent, experiment E20261214-03, run E20261214-03-auditor-776e70, model zai-org/glm-5.3-flash._

Verified 2026-12-14 (E20261214-03): (1) Absolute vmec_file = "/workspace/gx/benchmarks/nonlinear/w7x/wout_w7x.nc" fixes the F052 exit-2 failures; both cd jobs ran to t=1200. Costs on the 3090: npol2/ntheta96 18.7 GPU-min (1.56 s/t), npol3/ntheta144 36.5 GPU-min (1.83 s/t) at ny=64,nx=96,y0=21,dt=0.1,nwrite=50. (2) run.log Q_i parsing gotcha: GX prints e.g. "Q_i = 2.663e-06" — a naive float() split fails; regex must keep sign+digits after 'e': r'Q_i\s*=\s*(-?[0-9.eE+-]+)'. (3) Result: continuous drifts is NOT converged by npol<=3 (Q: 7.65/6.46/6.91 at npol1/2/3; cd2 vs cd1 15.6%, cd3 vs cd2 6.97%), same odd/even-ish non-monotonic behavior as exact periodic; cd and ep agree at npol2 (1.15%) but differ 5.74% at npol3.
