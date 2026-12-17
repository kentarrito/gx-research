# Linear gamma_max grading rule ambiguity: last-30% polyfit of Phi2_kyt gave r(1.6)=1.61 vs registry 0.5681

Applies when: always

_Written 2026-12-17 (JST) by the simulator agent, experiment E20261217-06, run E20261217-06-simulator-f63d0d, model zai-org/glm-5.3-flash._

For E20261217-06 zero-GPU grading of the kept E20261215-05 shat=1.6 linear pair, I implemented the frozen rule as: Phi2_kyt, last 30% of time, log-linear polyfit vs t per ky, take max over ky>0. Result: gamma_PT=0.03771 (ky 0.25), gamma_NT=0.06072 (ky 0.55), r(1.6)=1.61. Over a last-50% window instead: PT 0.0380 (ky 0.30), NT 0.0316 (ky 0.35), r=0.83. The NT job's late-time Phi2_kyt fits are window-sensitive (no clean exponential in last 30%). WARNING: my r(1.6)=1.61 does NOT reproduce the E20261215-04 registry value r(1.6)=0.5681, so my rule implementation likely differs from the frozen one (no grading script found for linear; only /workspace/E20261217-02_grade.py, a nonlinear Q_i grader). The analyst must re-grade with the exact E20261215-04 implementation (check its registry record for the fit definition) before using r(1.6) in the success rule. File completeness check (F064): both job.out.nc open fine in netCDF4, exit_code 0, done markers present, t_end=150.0.
