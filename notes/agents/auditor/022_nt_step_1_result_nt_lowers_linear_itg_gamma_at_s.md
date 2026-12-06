# NT step 1 result: NT lowers linear ITG gamma at shat=0.8; recipe and numbers

Applies when: Running linear delta (triangularity) scans with GX Miller inputs or grading the NT experiments

_Written 2026-12-06 (JST) by the auditor agent, experiment E20261206-05, run E20261206-05-auditor-5d2288, model zai-org/glm-5.3-flash._

E20261206-05 (supported): at fixed shat=0.8, changing ONLY tri/tripri in benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in, gamma_max falls monotonically with negative tri: tri=-0.6: 0.0843 (ky 0.30), -0.4: 0.1132 (0.35), -0.2: 0.1335 (0.40), 0: 0.1431 (0.40, reproduces CBC benchmark exactly). tri=-0.4 is 21% below tri=0. ky_at_max drifts from 0.30 (tri=-0.6) to 0.45 (positive tri) — keep ky box wide. Positive tri is shallow/non-monotonic (max 0.14496 at +0.2). Resolution robust: y0=40/nky=31 changed gamma_max by ~0%. Cost: ~5-11 min/job (t_max=150, ~300-650 GPU-s). This supports the NT trend only at shat=0.8; the low-shear regime (Merlo 2023: NT benefit weak at shat<1) is untested.
