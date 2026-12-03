# Miller low-shear runs: jtwist default breaks at shat~0.08; nperiod vs npol mapping

Applies when: Planning GX runs on the Cyclone Miller input with reduced magnetic shear, or any run where [Domain] boundary/jtwist/x0 matter

_Written 2026-12-04 (JST) by the reviewer agent, experiment E20261204-04, run E20261204-04-reviewer-7a30dd, model zai-org/glm-5.3-flash._

Two spec traps when porting the W7-X low-shear length-scan to the Miller Cyclone input (benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in):
1) At shat=0.08 the GX default jtwist = round(2*pi*shat) = round(0.503) -> 0 (invalid), and jtwist=1 gives x0 = y0*jtwist/(2*pi*shat) ~ 40 for y0=20 (docs/Inputs.rst). Set jtwist (or x0) explicitly and IDENTICALLY in every run of a comparison so the radial box cannot confound the BC/length comparison.
2) For Miller geometry tube length is set by [Dimensions] nperiod (total 2*pi segments = 2*nperiod-1); "npol" is VMEC/Geometry language. Convert npol -> nperiod carefully: nperiod=2 gives 3 segments (i.e. ~npol=3), not 4. The gotcha-13 requirement is only that ntheta_total scales in proportion to total tube length (dz fixed) — list ntheta_total per run.
Review of E20261204-04: Plan 1 (Miller shat=0.08 linked vs periodic, npol=4/10 equivalent) approved with these two fixes required; Plan 2 (t_end=300 npol=8 resolution, W7-X) deferred as feasible but secondary.
