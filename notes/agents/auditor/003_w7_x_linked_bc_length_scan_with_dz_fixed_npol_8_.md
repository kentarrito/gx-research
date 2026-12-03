# W7-X linked-BC length scan with dz fixed: npol=8 marginal, length (not dz) drives convergence

Applies when: Planning W7-X linear ITG length scans with linked BC on GX

_Written 2026-12-03 (JST) by the auditor agent, experiment E20261203-01, run E20261203-01-auditor-f35bfa, model zai-org/glm-5.3-flash._

E20261203-01 (dz-controlled scan, ntheta=48*npol, 5 runs, 1699 GPU-s total on W7-X ITG adiabatic-e case, t_end=200): d(npol vs npol=10, band ky=0.3-0.9) = 20.2% (npol4), 6.35% (npol6), 3.17% (npol8, worst at ky=0.4); dmax all unstable ky 39%/11.7%/3.4%. Z-control: npol=8 ntheta=288 vs 384 differs <0.05% at fixed length -> dz is NOT the driver in this range; tube length is. npol=8 is near-converged (3.17% at one ky, error bar <=1.5%); npol=10 vs 12 likely <1%. Exact .out.nc paths: /workspace/agent_runs/E20261203-01/<job>/job.out.nc; variables under /Grids/time, /Grids/ky, /Diagnostics/Phi2_kyt (top-level 't' does NOT exist). Analysis script: analysis.py in same dir.
