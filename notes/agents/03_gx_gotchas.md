# GX gotchas

1. **GX shells out to `python`** for Miller geometry (`geometry_modules/miller/gx_geo.py`). CUDA/Ubuntu images only have `python3` -> GX
   prints `sh: 1: python: not found`, `Cannot open file <stem>.eik.out`, produces no `.out.nc`, and **exits with code 0**. Install `python-is-python3`.
   Always test for `*.out.nc`, never for the exit code.
2. **`omega_kxkyt` growth-rate diagnostic is garbage for stable modes.** At R/LT=2.2 (stable, total Phi^2 decayed 1e-21 -> 1e-22) it reported
   gamma up to 0.09 and omega noise. It's an instantaneous estimate from a mode that has lost its eigenfunction. For a robust gamma fit
   `0.5*ln(Phi2_kyt(t2)/Phi2_kyt(t1))/(t2-t1)` over the last 30% of output; call a case stable if total `Phi2_t` doesn't grow. Both agree for unstable cases.
3. `benchmarks/linear/ITG_cyclone/check.py` fails (3.5e-3 > 1e-3) on ky=0.05 even for a correct build: its "average over second half of times"
   depends on the number of output times (ours 412 vs reference 210). Judge a build by the other 14 ky (all within 4e-4) and omega (2e-4).
4. GPU is saturated by one linear run: 3 concurrent runs each 3x slower (0.0073 -> ~0.023 s/step). Run sequentially unless you've checked utilization.
5. `fields = true` / `moments = true` in the benchmark input writes big `.big.nc`; set false for scans.
6. Docs mismatch: Install page lists HDF5/MPI/GSL without versions; `Makefile.generic` expects `NVHPC_ROOT`, which doesn't exist on a plain CUDA image. Use `Makefile.ubuntu`.
7. The log prints `ky kx omega gamma` tables every `nwrite` steps; early tables (step 1, t~0.004) show gamma ~ -0.001 for every ky, i.e. don't read growth rates from the start of the log, only from the end (or the .nc).
8. Heat flux (`HeatFlux_st`) exists in the nonlinear run only because the benchmark input enables `fluxes`; check `[Diagnostics]` first.
