# Open questions / next experiments

1. Bracket the linear critical gradient: a/LT in {1.3, 1.4, 1.5} (stable at 1.2, gamma 0.05 at 1.6).
2. Convergence of the nonlinear CBC flux: nhermite 8 -> 16/24, nlaguerre 4 -> 8, ny/nx up, y0 box size, t_max 400 -> 800; error bar by long-time averaging. ~7 min/run at base resolution.
3. Nonlinear R/LT scan (Dimits shift): flux vs a/LT in {1.6 ... 3.0}; compare to the linear threshold.
4. Kinetic electrons (`itg_miller_kinetic_electrons.in`, `cyclone_miller_kinetic_electrons.in`) and the stellarator cases (`benchmarks/nonlinear/w7x`, `wout_w7x.nc` ships with the repo).
5. Does running 2 jobs concurrently ever help (small nonlinear boxes may not saturate the GPU)? E2 says no for the linear case.
6. SEIMEI agent on GX: exp11-style "drop a feature" patches in `src/*.cu` (hypercollisions, nonlinear ExB, Boltzmann response), graded by gamma(ky) vs
   the reference `*_correct.out.nc` / `Q_i`. Needs SEIMEI + an LLM key on the GPU host (user decision, third-party host) or SEIMEI driving GX over ssh.
7. Multi-GPU (`MultiGPU.html`, needs SLURM per the docs) - not read in detail.
8. Candidate research projects (10 ideas, cost/novelty/gradability review, 2026-12-02): `../research_ideas/README.md`. Recommended order 03 (low-shear BCs) -> 10 (budgeted MF-BO) -> 01 (NT x shear).
   Planning numbers from the GX paper (A100): adiabatic CBC (4,8) t=1000 5.5 min; kinetic-electron CBC (4,16) t=600 159 min on 4 A100 (~120x adiabatic cost).
