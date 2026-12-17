# gx-research — GX gyrokinetic code on Vast.ai GPUs

Layout: `scripts/` (setup + run + analysis scripts), `results/` (plots, summary json), `slides/` (talks about these experiments, one `YYYY-MM-DD_<topic>/` folder each with figure script + deck source, see `slides/README.md`), `notes/agents/` (everything an
agent learned while running experiments; **start there**: `notes/agents/README.md`), `notes/research_ideas/` (feasibility
reviews of candidate GX research projects: cost, clarity, gradability, novelty), `notes/agent_structure.md` (proposed
multi-agent structure for autonomous GX research: planner/reviewer/simulator/verifier/auditor, notes + rmtrain, cost cap),
`agentloop/` (its implementation: seimei agents + Vast GPU + 5 USD/day cap; **daily 06:00 JST cron PAUSED since 2026-12-17** (resume: `bash scripts/cron_agent_day.sh --install 8`; the watchdog cron stays on) via
`scripts/cron_agent_day.sh`, up to 8 loops: 4 on the low-shear BC problem (nonlinear), then 4 on negative triangularity
(idea 01), each with half the cap, see `agentloop/problems.py`; a phone push at start and after every loop; manual run `bash scripts/run_agent_day.sh 2`),
`notes/agents/feedback/` (feedback on runs/outcomes from the user, Claude or agents; injected into every loop agent's context),
`results/agent_loop/` (experiment registry + per-agent-run tracking). A **daily Claude Code review** (cloud scheduled task "GX daily review", 12:46 JST, fresh session on this EC2 via the bridge, visible in the
Claude app; prompt `scripts/claude_daily_review_prompt.md`, may edit only `notes/agents/**`; headless fallback `scripts/claude_daily_review.sh`) reviews each agent day, writes `notes/agents/claude_review/<date>.md` and steers the next day through feedback items. Large raw output (`*.nc`) is not kept here; the agent loop copies job folders to the untracked `.agentloop/outputs/` on the EC2 so they survive the daily teardown (`gx_restore`).

GX (https://gx.readthedocs.io, repo `https://bitbucket.org/gyrokinetics/gx`) is a GPU-native gyrokinetic code
(Hermite-Laguerre velocity space, pseudo-spectral in x/y). This experiment sets it up on one rented Vast.ai GPU and runs
first physics experiments. It is the GPU follow-up of exp11 (GKV, Fortran/CPU) and the base for SEIMEI agent experiments on GX.

## Host (2026-12-01)

| | |
|---|---|
| Vast instance | label `kentarrito-gx` (1x RTX 3090 24 GB, ~$0.20/h), destroyed 2026-12-02; look up by label with the v1 API (`.env.ec2` has no GX instance ID) |
| Image | `nvidia/cuda:12.4.1-devel-ubuntu22.04` (nvcc 12.4; docs ask for NVIDIA HPC SDK <= 23.11 = CUDA <= 12.3-era, 12.4 works) |
| GX commit | `3865a537` (Merged in next, PR #76) |
| Build | `scripts/setup_gx_vast.sh 86` (~1 min build; apt cuTENSOR 2.2 + NCCL 2.21 from the NVIDIA repo in the image, Ubuntu `libnetcdf-mpi-dev`, OpenMPI, GSL) |

Create the instance (from this machine, `vastai` CLI in `~/.venv-vast`, key `VAST_API_KEY` in `.env.ec2`):
```bash
vastai search offers 'num_gpus=1 verified=true rentable=true direct_port_count>=1 disk_space>=60 gpu_name in [RTX_4090,RTX_3090,RTX_A6000,RTX_A5000] reliability>0.98' -o dph_total
vastai create instance OFFER_ID --image nvidia/cuda:12.4.1-devel-ubuntu22.04 --disk 60 --label kentarrito-gx --ssh --direct
scp -P PORT scripts/*.sh scripts/*.py root@IP:/workspace/ && ssh -p PORT root@IP 'bash /workspace/setup_gx_vast.sh 86'
vastai destroy instance ID      # stops billing (everything on the instance is lost)
```

### Gotchas
- **GX shells out to `python`** (Miller geometry: `geometry_modules/miller/gx_geo.py`). The CUDA image only has `python3`:
  without `python-is-python3` GX prints `Cannot open file *.eik.out` and **still exits 0**. Check that `*.out.nc` exists, not the exit code.
- `Makefile.ubuntu` is the right template (apt paths); only `CUDAARCH` needs changing (86 = 3090/A6000, 89 = 4090, 80 = A100).
- One linear run already saturates the 3090: 3 runs in parallel each got 3x slower (0.0073 -> 0.023 s/step), no throughput gain.
- GX's `omega_kxkyt` growth-rate diagnostic is noise for **stable** cases (it reported gamma=0.09 at R/LT=2.2 while Phi^2 decayed).
  `scripts/analyze_linear.py` therefore fits gamma from `Phi2_kyt` and flags a case stable when total Phi^2 does not grow.

## Experiment 1 — linear Cyclone base case benchmark (validation)

`benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in` (Miller circular, q=1.4, s=0.8, R/a=2.78, a/LT=2.49,
a/Ln=0.8, adiabatic electrons; 16 ky, 48 Hermite x 16 Laguerre, t_max=150). Runtime **5.0 min** (0.0073 s/step).

- Peak growth rate **gamma = 0.143 v_ti/a at ky rho_i = 0.40**, omega = 0.307 (the standard CBC result).
- `check.py` vs the repo's reference output: frequencies max rel. diff 2.2e-4 (pass). Growth rates: all ky within 4e-4 except
  ky=0.05 (3.5e-3), so `check.py` prints `TEST FAILS` (tolerance 1e-3). Cause: ky=0.05 is the slowest-growing, least converged
  mode and our run wrote 412 output times vs 210 in the reference, so the "average over second half" window differs. Not a build problem.
- Plot: `results/cbc_benchmark.png`.

## Experiment 2 — ITG drive scan (linear critical gradient)

`scripts/run_tprim_scan.sh`: same input, a/LT in {0.8, 1.2, 1.6, 2.0, 2.49, 3.0} (R/LT = 2.78 x a/LT), fields/moments output off.
~12-15 min per case when 3 share the GPU (total ~30 min wall).

| a/LT | R/LT | gamma_max (v_ti/a) | ky rho_i at max | omega at max |
|---|---|---|---|---|
| 0.8 | 2.22 | stable (Phi^2 decays) | - | - |
| 1.2 | 3.33 | stable (Phi^2 decays) | - | - |
| 1.6 | 4.44 | 0.052 | 0.35 | 0.206 |
| 2.0 | 5.56 | 0.097 | 0.40 | 0.269 |
| 2.49 | 6.92 | 0.143 | 0.40 | 0.307 |
| 3.0 | 8.33 | 0.192 | 0.45 | 0.395 |

- gamma_max rises almost linearly with R/LT (~0.04 per unit) above threshold; the linear ITG critical gradient for this
  CBC setup (R/Ln = 2.2) is between **R/LT = 3.3 and 4.4**, consistent with the commonly quoted linear threshold ~4.
- The most unstable ky shifts slightly to larger ky with stronger drive (0.35 -> 0.45).
- Data: `results/tprim_scan_summary.json` (gamma/omega vs ky for every case), plot `results/tprim_scan.png`.

## Experiment 3 — nonlinear Cyclone base case (ITG turbulence)

`scripts/run_nonlinear_cyclone.sh`: GX's `benchmarks/nonlinear/cyclone/cyclone_miller_adiabatic_electrons.in`
(nx=192, ny=64, 8 Hermite x 4 Laguerre, t_max=400, RK3, a/LT=2.49). Runtime **6.9 min** (15.5k steps, 0.027 s/step).

- Linear phase until t~45, overshoot burst (Q_i ~ 19) at t~55, then saturated turbulence from t~100.
- **<Q_i>/Q_GB = 7.62 ± 0.12** (t = 200-400, block-averaged error; std of the signal 0.56; Q_GB with L_ref = a).
  GX's own `post_processing/heat_flux.py` gives the same 7.62 (it averages the second half).
- Heat-flux spectrum peaks at **ky rho_i ~ 0.18**, well below the linear peak (0.40): the usual nonlinear downshift to longer wavelengths.
- Low velocity resolution (8x4) benchmark case: good for fast checks, not a converged flux. Data `results/nl_summary.json`, plot `results/nl_cyclone.png`.
  Raw output (`nl.out.nc`, 25 MB, + restart) stays on the instance under `/workspace/runs/nl_cyclone/`.

## Next steps (SEIMEI on GX)
- exp11-style dataset for GX: patches that drop a physics feature in `src/*.cu` (e.g. the nonlinear ExB term, the
  hypercollision operator, the Boltzmann response), with the CBC benchmarks above as the automatic grader
  (gamma(ky) / heat flux vs the reference), then run the SEIMEI code_act agent to restore them.
- Needs: seimei installed on the GPU instance (code_act runs commands where seimei runs) + an LLM key on a third-party host
  (user decision), or a local seimei driving GX over SSH.
