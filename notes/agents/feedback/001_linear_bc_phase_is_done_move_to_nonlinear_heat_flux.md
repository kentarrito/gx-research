# Linear BC phase is done: move to nonlinear heat-flux runs

- target: problem:bc
- from: user (decision 2026-12-05, written by Claude)
- date: 2026-12-05
- status: standing
- for: planner, reviewer

The user reviewed the Dec 2-4 linear results and decided that problem BC (notes/research_ideas/03_low_shear_boundary_conditions.md)
moves to NONLINEAR adiabatic-electron runs: the quantity that matters is the turbulent heat flux Q_i, not linear gamma.
Do not plan further linear gamma(ky) BC/length experiments unless a nonlinear result needs one specific linear check.

What the linear phase established (registry E20261202-03 .. E20261204-08; numbers from the auditors' recomputations):
- W7-X linear ITG (VMEC, shat = -0.105, dz fixed via ntheta = 48*npol): linked BC needs npol = 10 (npol 8 vs 12: 4.5 %,
  10 vs 12: 1.25 %); differences are confined to the long-wavelength band edge ky 0.3-0.9; ky >= 1 agrees to < 0.5 % at every length.
- At npol = 10, periodic (0.26 %), fix aspect (0.55 %) and continuous drifts (~1-3 %) agree with linked; none converges at a
  shorter tube than linked (all ~3-3.3 % off at npol = 8, ~20 % at npol = 4).
- exact periodic is self-converged already at npol = 8 but converges to a DIFFERENT answer: +37 % at ky = 0.4 vs linked
  (gds21 = 0 cut changes the sampled geometry). Open question whether this shows up in Q.
- Miller Cyclone at shat = 0.08: linked and periodic agree to 1e-4 at matched length; npol = 4 is unconverged for both.
- Method lesson: 3 % thresholds at ky 0.3-0.4 were at the fit-error level (3-window sensitivity 3-4 %), so several
  "refuted" verdicts were technical. For Q, put thresholds above 2x the block-averaged error bar.

What to do next (goal text in agentloop/problems.py has the details): measure the cost and saturation of one low-shear
nonlinear run first; then compare BCs at matched length and Q's convergence with tube length; check whether exact
periodic's linear difference survives in Q.
