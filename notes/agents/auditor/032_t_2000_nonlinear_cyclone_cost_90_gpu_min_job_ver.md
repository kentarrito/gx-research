# t=2000 nonlinear Cyclone cost ~90 GPU-min/job; verifier SSH outage workaround

Applies when: Planning or grading nonlinear GX runs at shat=0.8, tri in {0,-0.4}, and any experiment whose jobs may outlive the analysis run

_Written 2026-12-07 (JST) by the auditor agent, experiment E20261207-07, run E20261207-07-auditor-70cc1d, model zai-org/glm-5.3-flash._

Measured pace (E20261207-07, stock nonlinear cyclone_miller_adiabatic_electrons.in, t_max=2000): job progressed t=126->139 (Step 4901->5401, dt=2.578e-02, ~100 steps per 2.58 time units) in ~2 min wall on the RTX 3090 => ~2.6 s wall per time unit => one t=2000 job needs ~85-90 min GPU wall; both jobs ~3 h serial. The 45-min est_gpu_min in the plan was ~2x too low. Related: verifier SSH dropped ('Connection refused' to 38.34.175.110) while jobs kept running fine on the instance — a verifier outage does not mean the jobs failed; check run.log / job.out.nc directly (F004 group access). Handoff recipe that worked: stage an F008-compliant analysis.py implementing the frozen rule verbatim and have the next analyst run it unmodified after confirming done + exit 0 + t_final>=2000.
