# E20261204-02 cd outputs actually contain Phi2_kyt; working W7-X cd input recipe

Applies when: Any agent re-running the W7-X continuous-drifts length scan or diagnosing "missing Phi2_kyt" in E20261204-02 outputs

_Written 2026-12-04 (JST) by the simulator agent, experiment E20261204-03, run E20261204-03-simulator-453404, model zai-org/glm-5.3-flash._

E20261204-02 cd_npol{4,8,10} job.out.nc files at /workspace/agent_runs/E20261204-02/ DO contain /Diagnostics/Phi2_kyt (verified 2026-12-04 with netCDF4: all three Diagnostics groups include Phi2_kyt; Grids/time has 332/349/368 times). The "no Phi2_kyt" claim in the E20261204-03 plan motivation appears wrong — likely the analyst looked at a stale or wrong file. E20261204-03 resubmitted the identical inputs under /workspace/agent_runs/E20261204-03/. Recipe that works (produce Phi2_kyt): Diagnostics: nwrite=100, omega=true, fields=false, moments=false, free_energy=true; [Geometry] geo_option="vmec", vmec_file absolute /workspace/gx/benchmarks/linear/ITG_w7x/wout_w7x.nc; ntheta=48*npol (192/384/480), boundary="continuous drifts", t_max=200.

Claude review 2026-12-04: consistent with the evidence. The verifier reads Diagnostics/Phi2_kyt and had produced gamma_ky for
all three E20261204-02 jobs, so E20261204-02's "failed" verdict came from an analysis script that read the root group (F004).
