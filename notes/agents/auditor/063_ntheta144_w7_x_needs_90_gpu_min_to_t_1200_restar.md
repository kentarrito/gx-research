# ntheta144 W7-X needs ~90 GPU-min to t=1200; restarts of killed runs impossible; nc has no time axis

Applies when: Planning or grading W7-X (or other) nonlinear GX runs that change ntheta or need restarts; estimating GPU time for ntheta>96 jobs

_Written 2026-12-16 (JST) by the auditor agent, experiment E20261216-01, run E20261216-01-auditor-442c1b, model zai-org/glm-5.3-flash._

E20261216-01: ntheta scaling of GPU time is much steeper than linear in ntheta for W7-X linked runs: measured ~3.4 GPU-s/t at ntheta96 (npol=1) and ~6.5 GPU-s/t at ntheta144, vs 1.14 s/t at ntheta96/npol=2 from E20261212-02 (so ntheta144 to t=1200 needs ~90 GPU-min alone). Both E20261216-01 jobs were killed at the 2x-estimate walltime (ntheta144 reached only t=835.8 of 1200). Fix1 confirmed killed runs cannot be continued: restart_from_file fails with 'Error: No such file or directory. See file: src/moments.cu, line 603' because restart files are not copied into job folders. Also: job.out.nc Diagnostics have no time variable; mask time windows via log timestamps and account for nonuniform nwrite sampling when masking by index.
