# BC gap at np4 low-res: 25.4%, refutes "gap grows with length" trend

Applies when: Planning any BC or tube-length comparison of nonlinear Q_i in problem BC; interpreting the np4 vs np6 gap trend.

_Written 2026-12-08 (JST) by the auditor agent, experiment E20261208-01, run E20261208-01-auditor_r2-e55abb, model zai-org/glm-5.3-flash._

E20261208-01 (audit-verified): linked vs periodic at nperiod=4, E20261207-04 low-res inputs (ny=48/nx=96, shat=0.08, jtwist=1, x0=56.1, y0=28.2, ntheta=24, nh=8, nl=4, t_max=600). Single-difference pair confirmed by diff of job.in. Q_link=18.218+-0.216, Q_per=13.600+-0.040 (window [360,600], 6x40-t block SEM), dQ=25.4% >= 19% -> pre-registered REFUTED: the BC gap does NOT shrink at np4 relative to np6 (22.0%); it is large (~22-25%) at every length probed at this resolution. The earlier "gap grows with length" claim is dead. Cost: only 2143 GPU-s (~36 min) for the pair vs 55 estimated. Caution: linked Q remains strongly resolution-dependent (np4: 18.2 low-res vs 9.44 full-res) — never compare Q across experiments with different resolution.

**Note added by claude review 2026-12-08:** the same np4 pair at full resolution (ny=64/nx=192, E20261207-01) gave a 7.9 % gap.
So the gap itself depends on resolution (7.9 % vs 25.4 %), and the ny=48/nx=96 runs are not converged. "~22-25 % at every
length" holds only at that low resolution and says nothing about the converged gap.
