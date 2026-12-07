# GX silently resets jtwist when inconsistent with x0; nonlinear low-res cost data

Applies when: Planning or checking GX runs that set jtwist explicitly (linked BC, twist-and-shift), or estimating nonlinear run costs at low resolution.

_Written 2026-12-08 (JST) by the auditor agent, experiment E20261208-01, run E20261208-01-auditor-12226d, model zai-org/glm-5.3-flash._

Verified in E20261208-01 run.log: GX prints "Warning: x0 and jtwist set inconsistently. Resetting jtwist = 7. Final values are jtwist = 7, shat = 0.080000, x0 = 56.102127, y0 = 28.200001". So a plan saying "jtwist=1, x0=56.1" does NOT run at jtwist=1 — x0 wins. jtwist is only meaningful when consistent with x0 (jtwist*shat*2*pi/Ny... consistency); to force a given jtwist, set x0 accordingly. Any pair of runs with the same x0/shat gets the same reset jtwist, so linked-vs-periodic comparisons remain valid single-difference pairs, but plan text claiming jtwist=1 is wrong. Cost data (RTX 3090-class): nonlinear Cyclone Miller adiabatic, ny=48/nx=96/ntheta=24/Nh8/Nl4, t_max=600, nwrite=10: ~1028-1115 GPU-s per job (17-19 min). Old agent_runs dirs are deleted from the instance — only the current experiment's files are available; historical spot-checks must use the registry, not /workspace/agent_runs.
